# Generates the Nuka-Cola watch face images (white on transparent, alpha2bit on the watch).
#   The colour background (the poster animation) is made by make-background.py, not here.
#   The time and text strips (and every outline strip) are made by make-text.py; run it after this script.
#   Dynamic strip made here (slid inside a small clipping window):
#     wx-q.png    weather icons 0-8 + no-data, cells 30 x 30
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path $here

$S = 466
$WHITE = [System.Drawing.Brushes]::White

function New-Layer([int]$w = $S, [int]$h = $S) {
  $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias
  $g.Clear([System.Drawing.Color]::Transparent)
  return @($bmp, $g)
}
function Save-Layer($bmp, [string]$name) {
  $bmp.Save((Join-Path $root $name), [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
}
function New-Pen([double]$w) {
  $p = New-Object System.Drawing.Pen ([System.Drawing.Color]::White), ([single]$w)
  $p.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
  $p.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
  $p.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
  return $p
}
function Add-RoundRect($g, [double]$x, [double]$y, [double]$w, [double]$h, [double]$r, $pen) {
  $d = 2 * $r
  $path = New-Object System.Drawing.Drawing2D.GraphicsPath
  $path.AddArc([single]$x, [single]$y, [single]$d, [single]$d, 180, 90)
  $path.AddArc([single]($x + $w - $d), [single]$y, [single]$d, [single]$d, 270, 90)
  $path.AddArc([single]($x + $w - $d), [single]($y + $h - $d), [single]$d, [single]$d, 0, 90)
  $path.AddArc([single]$x, [single]($y + $h - $d), [single]$d, [single]$d, 90, 90)
  $path.CloseFigure()
  if ($pen) { $g.DrawPath($pen, $path) } else { $g.FillPath($WHITE, $path) }
  $path.Dispose()
}
function Draw-Centered($g, [string]$text, [string]$family, [double]$size, $style, [double]$cx, [double]$cy) {
  $font = New-Object System.Drawing.Font ($family), ([single]$size), $style, ([System.Drawing.GraphicsUnit]::Pixel)
  $sf = New-Object System.Drawing.StringFormat
  $sf.Alignment = [System.Drawing.StringAlignment]::Center
  $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
  $sf.FormatFlags = [System.Drawing.StringFormatFlags]::NoWrap
  $g.DrawString($text, $font, $WHITE, (New-Object System.Drawing.PointF([single]$cx, [single]$cy)), $sf)
  $font.Dispose(); $sf.Dispose()
}
function Fit-Font($g, [string]$text, [string]$family, $style, [double]$maxSize, [double]$maxW, [double]$maxH) {
  $s = $maxSize
  while ($s -ge 6) {
    $font = New-Object System.Drawing.Font ($family), ([single]$s), $style, ([System.Drawing.GraphicsUnit]::Pixel)
    $sz = $g.MeasureString($text, $font)
    $font.Dispose()
    if ($sz.Width -le $maxW -and $sz.Height -le $maxH) { return $s }
    $s -= 0.5
  }
  return 6
}
function Draw-FitCentered($g, [string]$text, [string]$family, $style, [double]$maxSize, [double]$cx, [double]$cy, [double]$maxW, [double]$maxH) {
  $s = Fit-Font $g $text $family $style $maxSize $maxW $maxH
  Draw-Centered $g $text $family $s $style $cx $cy
  return $s
}
function Draw-VerticalCentered($g, [string]$text, [string]$family, [double]$size, $style, [double]$cx, [double]$cy) {
  $state = $g.Save()
  $g.TranslateTransform([single]$cx, [single]$cy)
  $g.RotateTransform(-90)
  Draw-Centered $g $text $family $size $style 0 0
  $g.Restore($state)
}
function Draw-Star($g, [double]$cx, [double]$cy, [double]$r) {
  $k = $r * 0.28
  $pts = @(
    (New-Object System.Drawing.PointF([single]$cx, [single]($cy - $r))),
    (New-Object System.Drawing.PointF([single]($cx + $k), [single]($cy - $k))),
    (New-Object System.Drawing.PointF([single]($cx + $r), [single]$cy)),
    (New-Object System.Drawing.PointF([single]($cx + $k), [single]($cy + $k))),
    (New-Object System.Drawing.PointF([single]$cx, [single]($cy + $r))),
    (New-Object System.Drawing.PointF([single]($cx - $k), [single]($cy + $k))),
    (New-Object System.Drawing.PointF([single]($cx - $r), [single]$cy)),
    (New-Object System.Drawing.PointF([single]($cx - $k), [single]($cy - $k)))
  )
  $g.FillPolygon($WHITE, $pts)
}
function Draw-Radiation($g, [double]$cx, [double]$cy, [double]$r, [double]$penW) {
  $pen = New-Pen $penW
  $g.DrawEllipse($pen, [single]($cx - $r), [single]($cy - $r), [single](2 * $r), [single](2 * $r))
  $g.FillEllipse($WHITE, [single]($cx - 0.22 * $r), [single]($cy - 0.22 * $r), [single](0.44 * $r), [single](0.44 * $r))
  $g.FillPie($WHITE, [single]($cx - 0.72 * $r), [single]($cy - 0.72 * $r), [single](1.44 * $r), [single](1.44 * $r), -60, 40)
  $g.FillPie($WHITE, [single]($cx - 0.72 * $r), [single]($cy - 0.72 * $r), [single](1.44 * $r), [single](1.44 * $r), 70, 40)
  $g.FillPie($WHITE, [single]($cx - 0.72 * $r), [single]($cy - 0.72 * $r), [single](1.44 * $r), [single](1.44 * $r), 200, 40)
  $pen.Dispose()
}

# ---------------------------------------------------------------------------
# Dynamic strips
# ---------------------------------------------------------------------------
# Weather icons: 10 cells, 30 x 30
$bmp, $g = New-Layer 300 30
$wPen = New-Pen 2.2
# 0 clear: sun + rays
$g.FillEllipse($WHITE, 8, 8, 14, 14)
for ($i = 0; $i -lt 8; $i++) {
  $a = $i * [Math]::PI / 4
  $x1 = 15 + 11 * [Math]::Cos($a); $y1 = 15 + 11 * [Math]::Sin($a)
  $x2 = 15 + 14 * [Math]::Cos($a); $y2 = 15 + 14 * [Math]::Sin($a)
  $g.DrawLine($wPen, [single]$x1, [single]$y1, [single]$x2, [single]$y2)
}
# helper base X for each cell
function WxCell([int]$n) { return $n * 30 }
# 1 few clouds: small sun + cloud
$o = WxCell 1
$g.FillEllipse($WHITE, $o + 6, 4, 10, 10)
$g.FillEllipse($WHITE, $o + 4, 15, 10, 9)
$g.FillEllipse($WHITE, $o + 10, 11, 12, 11)
$g.FillEllipse($WHITE, $o + 17, 16, 9, 8)
# 2 scattered: cloud
$o = WxCell 2
$g.FillEllipse($WHITE, $o + 4, 13, 12, 11)
$g.FillEllipse($WHITE, $o + 10, 8, 14, 13)
$g.FillEllipse($WHITE, $o + 18, 14, 9, 10)
# 3 broken: two clouds
$o = WxCell 3
$g.FillEllipse($WHITE, $o + 2, 8, 10, 8)
$g.FillEllipse($WHITE, $o + 7, 6, 10, 8)
$g.FillEllipse($WHITE, $o + 12, 15, 12, 10)
$g.FillEllipse($WHITE, $o + 18, 11, 10, 10)
# 4 shower: cloud + few drops
$o = WxCell 4
$g.FillEllipse($WHITE, $o + 4, 8, 12, 10)
$g.FillEllipse($WHITE, $o + 11, 5, 14, 11)
$g.FillEllipse($WHITE, $o + 18, 9, 9, 9)
$g.DrawLine($wPen, $o + 9, 21, $o + 7, 26)
$g.DrawLine($wPen, $o + 16, 21, $o + 14, 26)
# 5 rain: cloud + many drops
$o = WxCell 5
$g.FillEllipse($WHITE, $o + 3, 7, 11, 10)
$g.FillEllipse($WHITE, $o + 10, 4, 14, 11)
$g.FillEllipse($WHITE, $o + 18, 8, 9, 9)
$g.DrawLine($wPen, $o + 7, 20, $o + 5, 26)
$g.DrawLine($wPen, $o + 13, 20, $o + 11, 26)
$g.DrawLine($wPen, $o + 19, 20, $o + 17, 26)
# 6 thunderstorm: cloud + bolt
$o = WxCell 6
$g.FillEllipse($WHITE, $o + 4, 7, 12, 10)
$g.FillEllipse($WHITE, $o + 11, 4, 14, 11)
$g.FillEllipse($WHITE, $o + 18, 8, 9, 9)
$bolt = @(
  (New-Object System.Drawing.PointF ($o + 15), 16),
  (New-Object System.Drawing.PointF ($o + 10), 23),
  (New-Object System.Drawing.PointF ($o + 15), 23),
  (New-Object System.Drawing.PointF ($o + 12), 29),
  (New-Object System.Drawing.PointF ($o + 21), 21),
  (New-Object System.Drawing.PointF ($o + 16), 21)
)
$g.FillPolygon($WHITE, $bolt)
# 7 snow: snowflake
$o = WxCell 7
for ($i = 0; $i -lt 3; $i++) {
  $a = $i * [Math]::PI / 3
  $x1 = $o + 15 - 10 * [Math]::Cos($a); $y1 = 15 - 10 * [Math]::Sin($a)
  $x2 = $o + 15 + 10 * [Math]::Cos($a); $y2 = 15 + 10 * [Math]::Sin($a)
  $g.DrawLine($wPen, [single]$x1, [single]$y1, [single]$x2, [single]$y2)
}
# 8 mist: horizontal lines
$o = WxCell 8
$g.DrawLine($wPen, $o + 5, 9, $o + 25, 9)
$g.DrawLine($wPen, $o + 2, 15, $o + 28, 15)
$g.DrawLine($wPen, $o + 6, 21, $o + 24, 21)
# 9 no data: dashes
$o = WxCell 9
$g.FillRectangle($WHITE, $o + 8, 13, 14, 4)
$g.Dispose(); Save-Layer $bmp 'wx-q.png'

$wPen.Dispose()
"wrote Nuka-Cola images in $root"
