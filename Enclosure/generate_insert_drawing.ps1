Add-Type -AssemblyName System.Drawing

$out = Join-Path $PSScriptRoot 'GMLAN_USB_M3_insert_drawing.png'
$bmp = New-Object System.Drawing.Bitmap 1400, 900
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.Clear([System.Drawing.Color]::White)

$black = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(25, 35, 45)), 5
$blue = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(0, 100, 210)), 3
$fill = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(225, 235, 245))
$dark = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(25, 35, 45))
$accent = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(0, 90, 200))
$title = New-Object System.Drawing.Font 'Arial', 30, ([System.Drawing.FontStyle]::Bold)
$font = New-Object System.Drawing.Font 'Arial', 22
$small = New-Object System.Drawing.Font 'Arial', 18

$g.DrawString('GMLAN USB - THREADED INSERT DRAWING', $title, $dark, 70, 45)
$g.DrawString('Part: lid central boss (one insert)', $font, $dark, 70, 105)

# Section through the lid boss: exterior opening at the top, narrow neck below.
$g.FillRectangle($fill, 300, 235, 500, 210)
$g.DrawRectangle($black, 300, 235, 500, 210)
$g.FillRectangle($fill, 443, 445, 214, 220)
$g.DrawLine($black, 300, 445, 443, 445)
$g.DrawLine($black, 443, 445, 443, 665)
$g.DrawLine($black, 657, 445, 657, 665)
$g.DrawLine($black, 657, 445, 800, 445)
$g.DrawLine($black, 443, 665, 657, 665)
$g.FillRectangle([System.Drawing.Brushes]::White, 528, 235, 44, 24)
$g.DrawLine($black, 528, 235, 528, 259)
$g.DrawLine($black, 572, 235, 572, 259)
$g.DrawLine($black, 528, 259, 535, 259)
$g.DrawLine($black, 565, 259, 572, 259)
$g.FillRectangle([System.Drawing.Brushes]::White, 535, 259, 30, 186)
$g.DrawLine($black, 535, 259, 535, 445)
$g.DrawLine($black, 565, 259, 565, 445)
$g.FillRectangle([System.Drawing.Brushes]::White, 537, 445, 26, 220)
$g.DrawLine($black, 537, 445, 537, 665)
$g.DrawLine($black, 563, 445, 563, 665)

# Dimension lines.
$g.DrawLine($blue, 528, 195, 572, 195)
$g.DrawLine($blue, 528, 180, 528, 215)
$g.DrawLine($blue, 572, 180, 572, 215)
$g.DrawString([char]0x2300 + '5.60 mm', $font, $accent, 475, 145)
$g.DrawString([char]0x2300 + '3.80 mm bore', $small, $accent, 575, 275)
$g.DrawString('0.80 mm', $small, $accent, 365, 232)
$g.DrawLine($blue, 850, 235, 850, 445)
$g.DrawLine($blue, 830, 235, 870, 235)
$g.DrawLine($blue, 830, 445, 870, 445)
$g.DrawString('7.00 mm', $font, $accent, 675, 325)
$g.DrawLine($blue, 443, 710, 657, 710)
$g.DrawLine($blue, 443, 690, 443, 730)
$g.DrawLine($blue, 657, 690, 657, 730)
$g.DrawString([char]0x2300 + '6.00 mm PCB-contact neck', $font, $accent, 400, 745)

$g.DrawString('INSERT TYPE', $font, $dark, 930, 210)
$g.DrawString('ELH1-M3*5.8*0.56-HD5.56', $font, $accent, 930, 250)
$g.DrawString('Quantity: 1', $font, $dark, 930, 310)
$g.DrawString('Location: central boss of LID', $font, $dark, 930, 355)
$g.DrawString('Flat installation area: 14.00 x 14.00 mm min.', $small, $dark, 930, 420)
$g.DrawString('Lower PCB-contact neck: dia 6.00 mm', $small, $dark, 930, 560)
$g.DrawString('Entry counterbore: dia 5.60 x 0.80 mm', $small, $dark, 930, 455)
$g.DrawString('Body bore: dia 3.80; total depth 7.00 mm', $small, $dark, 930, 490)
$g.DrawString('Install from the exterior/top face of lid', $small, $dark, 930, 525)
$g.DrawString('Drawing dimensions in millimetres. Not to scale.', $small, $dark, 70, 835)

$tmpOut = Join-Path $PSScriptRoot 'GMLAN_USB_M3_insert_drawing.new.png'
$bmp.Save($tmpOut, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
$black.Dispose()
$blue.Dispose()
$fill.Dispose()
$dark.Dispose()
$accent.Dispose()
$title.Dispose()
$font.Dispose()
$small.Dispose()
Move-Item -LiteralPath $tmpOut -Destination $out -Force
Write-Output $out
