<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-einvoice-xml-pdf-auto-ingest.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-einvoice-xml-pdf-auto-ingest'
)

$ErrorActionPreference = 'Stop'
$SkillId = '452'
$SkillSlug = 'aia-einvoice-xml-pdf-auto-ingest'
$RepoUrl = 'https://github.com/vbc-official/aia-einvoice-xml-pdf-auto-ingest.git'

$RequiredInputs = @(
    @{ Field = 'Nguồn nhận hóa đơn đầu vào'; Detail = 'Hộp thư kế toán chuyên dụng (Gmail/IMAP) hoặc thư mục Google Drive/OneDrive chứa file XML/PDF.' },
    @{ Field = 'Thông tin pháp nhân bên mua'; Detail = 'Tên công ty chuẩn, Mã số thuế (MST) và danh sách biến thể cho phép khi đối chiếu.' },
    @{ Field = 'Cấu trúc bảng đích (Google Sheets / ERP)'; Detail = 'Danh sách cột cần ghi: Ký hiệu, Số hóa đơn, Ngày lập, MST bán, Tên NCC, Tiền trước thuế, Thuế suất, Tiền thuế, Tổng tiền, Chi tiết dòng hàng.' },
    @{ Field = 'Quy tắc phân loại chi phí / Tài khoản kế toán'; Detail = 'Bảng ánh xạ từ khóa mặt hàng hoặc MST nhà cung cấp sang mã chi phí / bộ phận chịu phí.' }
)
$Checklist = @(
    'Luồng tự động đọc email/Drive, giải nén zip và phân tách XML/PDF.',
    'Bộ parser XML chuẩn Nghị định 123 và JSON Schema trích xuất dự phòng cho PDF.',
    'Template Google Sheets 2 lớp (Tổng hợp + Chi tiết) có cột trạng thái kiểm tra MST và sai số.',
    'Kịch bản kiểm thử với ít nhất 10 mẫu hóa đơn từ các nhà cung cấp khác nhau (VNPT, Viettel, MISA, Bkav).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tự động đọc, bóc tách hóa đơn điện tử XML/PDF vào Google Sheets / ERP'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
