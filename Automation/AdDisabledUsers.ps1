Import-Module ActiveDirectory

# =========================
# CONFIG (generic)
# =========================
$today = Get-Date

# OU (default primjer)
$targetOU = $env:TARGET_OU
if (-not $targetOU) {
    $targetOU = "OU=DisabledUsers,DC=example,DC=com"
}

# Log folder (default local)
$logPath = $env:LOG_PATH
if (-not $logPath) {
    $logPath = ".\\data"
}

# Create folder if not exists
if (!(Test-Path $logPath)) {
    New-Item -ItemType Directory -Path $logPath | Out-Null
}

$logFile = Join-Path $logPath ("DisabledUsers_{0}.csv" -f (Get-Date -Format 'yyyy-MM-dd'))

# =========================
# VARIABLES
# =========================
$processedUsers = @()
$errorCount = 0

# =========================
# GET EXPIRED USERS
# =========================
$expiredUsers = Get-ADUser -Filter {
    AccountExpirationDate -lt $today -and Enabled -eq $true
} -Properties AccountExpirationDate, DistinguishedName

foreach ($user in $expiredUsers) {

    Write-Host "Processing:" $user.SamAccountName

    try {
        Disable-ADAccount -Identity $user.SamAccountName

        # Remove from groups
        $groups = Get-ADPrincipalGroupMembership -Identity $user.SamAccountName
        foreach ($group in $groups) {
            if ($group.Name -ne "Domain Users") {
                Remove-ADGroupMember -Identity $group -Members $user.SamAccountName -Confirm:$false
            }
        }

        # Clear attribute
        Set-ADUser -Identity $user.SamAccountName -Replace @{extensionAttribute13=""}

        # Move to OU
        Move-ADObject -Identity $user.DistinguishedName -TargetPath $targetOU

        # SUCCESS
        $processedUsers += [PSCustomObject]@{
            Username       = $user.SamAccountName
            ExpirationDate = $user.AccountExpirationDate
            ProcessedTime  = Get-Date
            Status         = "Success"
            ErrorMessage   = ""
        }

        Write-Host "Done:" $user.SamAccountName
    }
    catch {
        $errorCount++

        # ERROR
        $processedUsers += [PSCustomObject]@{
            Username       = $user.SamAccountName
            ExpirationDate = $user.AccountExpirationDate
            ProcessedTime  = Get-Date
            Status         = "Failed"
            ErrorMessage   = $_.Exception.Message
        }

        Write-Host "ERROR:" $user.SamAccountName
        Write-Host $_.Exception.Message
    }
}

# =========================
# EXPORT CSV
# =========================
if ($processedUsers.Count -gt 0) {
    $processedUsers | Export-Csv -Path $logFile -NoTypeInformation -Encoding UTF8
    Write-Host "Log file created:" $logFile
}

# =========================
# FINAL STATUS
# =========================
if ($errorCount -gt 0) {
    Write-Host "WARNING: $errorCount user(s) failed"
}
else {
    Write-Host "All users processed successfully"
}