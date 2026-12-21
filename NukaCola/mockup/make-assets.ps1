# Generates the Nuka-Cola watch face images (white on transparent, alpha2bit on the watch).
#   Static full-screen art layers (tinted in wf.html):
#     base-q.png  cream: border, ticks, ribbons, labels, Vault Boy fill
#     ink-q.png   dark red: outlines, ribbon text, logo shadow, Vault Boy details
#     gold-q.png  gold: Nuka-Cola script logo, stars, Vault Boy hair, bottle label
#   Dynamic strips (slid inside small clipping windows):
#     big-q.png   time digits 0-9, cells 44 x 80
#     col-q.png   time colon, 13 x 80
#     small-q.png 5x7-ish text cells 18 x 26: 0-9, A-Z, ':', blank, '.', '%', '-', '/', degree, bullet, ','
#     vnum-q.png  rotated digits for the vertical side gauges, cells 24 x 18: 0-9, blank, '-'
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
# Static layers
# ---------------------------------------------------------------------------
$baseBmp, $gb = New-Layer
$inkBmp, $gi = New-Layer
$goldBmp, $gg = New-Layer

$pen3 = New-Pen 3
$pen2 = New-Pen 2
$pen1 = New-Pen 1.4

# Outer rings and tick marks (base cream)
$gb.DrawEllipse($pen3, 9, 9, 448, 448)
$gb.DrawEllipse($pen2, 20, 20, 426, 426)
for ($i = 0; $i -lt 72; $i++) {
  $a = $i * 2 * [Math]::PI / 72
  $major = ($i % 6 -eq 0)
  $r1 = if ($major) { 200 } else { 206 }
  $r2 = if ($major) { 212 } else { 212 }
  $pen = if ($major) { $pen2 } else { $pen1 }
  $x1 = 233 + $r1 * [Math]::Cos($a); $y1 = 233 + $r1 * [Math]::Sin($a)
  $x2 = 233 + $r2 * [Math]::Cos($a); $y2 = 233 + $r2 * [Math]::Sin($a)
  $gb.DrawLine($pen, [single]$x1, [single]$y1, [single]$x2, [single]$y2)
}

# Top fusion-core battery pill
Add-RoundRect $gb 106 36 254 54 27 $pen3
Add-RoundRect $gb 112 42 242 42 21 $pen1
# battery icon at right
Add-RoundRect $gb 322 49 25 17 4 $pen2
$gb.FillRectangle($WHITE, 347, 53, 4, 9)
$gb.FillRectangle($WHITE, 326, 53, 15, 9)
Draw-Centered $gb 'FUSION CORE' 'Impact' 14 ([System.Drawing.FontStyle]::Regular) 178 51

# Side gauge panels
Add-RoundRect $gb 20 172 30 178 14 $pen2
Add-RoundRect $gb 416 172 30 178 14 $pen2
Draw-VerticalCentered $gb 'AP STEPS' 'Impact' 11 ([System.Drawing.FontStyle]::Regular) 35 214
Draw-VerticalCentered $gb 'HR BPM' 'Impact' 11 ([System.Drawing.FontStyle]::Regular) 431 214

# Date ribbon (cream fill)
$ribbonPen = New-Pen 2
Add-RoundRect $gb 176 315 190 34 4 $null
$leftTail = @(
  (New-Object System.Drawing.PointF 177, 315),
  (New-Object System.Drawing.PointF 161, 319),
  (New-Object System.Drawing.PointF 169, 332),
  (New-Object System.Drawing.PointF 161, 345),
  (New-Object System.Drawing.PointF 177, 349)
)
$rightTail = @(
  (New-Object System.Drawing.PointF 365, 315),
  (New-Object System.Drawing.PointF 381, 319),
  (New-Object System.Drawing.PointF 373, 332),
  (New-Object System.Drawing.PointF 381, 345),
  (New-Object System.Drawing.PointF 365, 349)
)
$gb.FillPolygon($WHITE, $leftTail)
$gb.FillPolygon($WHITE, $rightTail)
$gi.DrawLine($pen1, 169, 326, 169, 338)
$gi.DrawLine($pen1, 373, 326, 373, 338)

# Bottom slogan ribbon
Add-RoundRect $gb 124 405 218 34 4 $null
$blTail = @(
  (New-Object System.Drawing.PointF 125, 405),
  (New-Object System.Drawing.PointF 109, 409),
  (New-Object System.Drawing.PointF 117, 421),
  (New-Object System.Drawing.PointF 109, 433),
  (New-Object System.Drawing.PointF 125, 437)
)
$brTail = @(
  (New-Object System.Drawing.PointF 341, 405),
  (New-Object System.Drawing.PointF 357, 409),
  (New-Object System.Drawing.PointF 349, 421),
  (New-Object System.Drawing.PointF 357, 433),
  (New-Object System.Drawing.PointF 341, 437)
)
$gb.FillPolygon($WHITE, $blTail)
$gb.FillPolygon($WHITE, $brTail)
Draw-FitCentered $gi 'ZAP YOUR THIRST!' 'Impact' ([System.Drawing.FontStyle]::Regular) 28 233 422 204 28 | Out-Null
$gi.DrawLine($pen1, 117, 414, 117, 428)
$gi.DrawLine($pen1, 349, 414, 349, 428)

# Small static labels
Draw-Centered $gb 'EST. 2044  ICE COLD' 'Arial' 14 ([System.Drawing.FontStyle]::Bold) 233 183
Draw-Centered $gb 'KCAL' 'Impact' 14 ([System.Drawing.FontStyle]::Regular) 150 358
# hazard icon next to KCAL
Draw-Radiation $gb 96 381 12 2

# Vault Boy (cream fills, ink details, gold hair/label)
# head
$gb.FillEllipse($WHITE, 87, 211, 52, 58)
# torso / jumpsuit
Add-RoundRect $gb 84 269 76 74 22 $null
# shoulders/collar
$gb.FillEllipse($WHITE, 80, 266, 36, 34)
# arm holding bottle (sleeve)
$sleevePen = New-Pen 17
$gb.DrawLine($sleevePen, 127, 286, 143, 262)
$gb.FillEllipse($WHITE, 139, 249, 15, 15)

# bottle: capsule rotated 45 degrees, bottom-right to mouth upper-left
$state = $gb.Save()
$gb.TranslateTransform([single]142, [single]250)
$gb.RotateTransform(45)
Add-RoundRect $gb -18 -7 36 14 6 $null
$gb.Restore($state)
# gold bottle label band
$state = $gg.Save()
$gg.TranslateTransform([single]142, [single]250)
$gg.RotateTransform(45)
$gg.FillRectangle($WHITE, [single]-8, [single]-7, [single]14, [single]14)
$gg.Restore($state)
# ink bottle outline + cap + details
$state = $gi.Save()
$gi.TranslateTransform([single]142, [single]250)
$gi.RotateTransform(45)
Add-RoundRect $gi -18 -7 36 14 6 $pen1
$gi.DrawLine($pen1, -18, -5, -18, 5)
$gi.DrawLine($pen1, -8, -7, -8, 7)
$gi.DrawLine($pen1, 6, -7, 6, 7)
$gi.Restore($state)

# ink head/face/body details
$gi.DrawEllipse($pen2, 87, 211, 52, 58)
$gi.FillEllipse($WHITE, 118, 231, 5, 7)     # eye
$gi.FillEllipse($WHITE, 132, 230, 5, 7)     # eye
$gi.DrawArc($pen2, 111, 240, 24, 18, 20, 120) # smile
$gi.DrawEllipse($pen1, 84, 235, 8, 12)      # ear
$gi.DrawLine($pen2, 95, 270, 112, 293)
$gi.DrawLine($pen2, 143, 270, 126, 293)
$gi.DrawLine($pen1, 113, 294, 127, 294)
$gi.DrawLine($pen1, 102, 310, 144, 310)
$gi.DrawLine($pen1, 100, 326, 146, 326)
# suit badge
Add-RoundRect $gg 106 287 28 22 5 $null
Add-RoundRect $gi 106 287 28 22 5 $pen1
Draw-Centered $gi 'N' 'Impact' 15 ([System.Drawing.FontStyle]::Regular) 120 298
# hair (gold) on top
$hair = New-Object System.Drawing.Drawing2D.GraphicsPath
$hair.StartFigure()
$hair.AddBezier([single]86, [single]230, [single]82, [single]202, [single]112, [single]198, [single]124, [single]215)
$hair.AddBezier([single]124, [single]215, [single]136, [single]205, [single]146, [single]224, [single]137, [single]234)
$hair.AddBezier([single]137, [single]234, [single]125, [single]222, [single]107, [single]222, [single]96, [single]232)
$hair.CloseFigure()
$gg.FillPath($WHITE, $hair)
$hair.Dispose()

# Nuka-Cola script logo: ink shadow first, gold text on top
$logoS = Fit-Font $gg 'Nuka-Cola' 'Segoe Script' ([System.Drawing.FontStyle]::Bold) 66 320 72
Draw-Centered $gi 'Nuka-Cola' 'Segoe Script' $logoS ([System.Drawing.FontStyle]::Bold) 235 132
Draw-Centered $gg 'Nuka-Cola' 'Segoe Script' $logoS ([System.Drawing.FontStyle]::Bold) 233 130
# subtitle dot and dashes
$gb.FillEllipse($WHITE, 226, 180, 6, 6)

# stars / sparkles (gold)
$stars = @(
  @(86, 112, 10), @(374, 100, 9), @(305, 90, 6), @(147, 180, 6),
  @(339, 180, 8), @(252, 100, 5), @(210, 393, 7), @(310, 386, 6),
  @(70, 260, 5), @(397, 264, 5)
)
foreach ($s in $stars) { Draw-Star $gg $s[0] $s[1] $s[2] }

# small radiation symbols around the top/logo
Draw-Radiation $gb 100 95 12 2
Draw-Radiation $gb 366 95 12 2

$pen1.Dispose(); $pen2.Dispose(); $pen3.Dispose(); $sleevePen.Dispose(); $ribbonPen.Dispose()
$gb.Dispose(); Save-Layer $baseBmp 'base-q.png'
$gi.Dispose(); Save-Layer $inkBmp 'ink-q.png'
$gg.Dispose(); Save-Layer $goldBmp 'gold-q.png'

# ---------------------------------------------------------------------------
# Dynamic strips
# ---------------------------------------------------------------------------
# Big time digits: cells 44 x 80
$bigW = 44; $bigH = 80
$bmp, $g = New-Layer ($bigW * 10) $bigH
$bigSize = Fit-Font $g '8' 'Impact' ([System.Drawing.FontStyle]::Regular) 74 38 70
for ($n = 0; $n -lt 10; $n++) {
  $font = New-Object System.Drawing.Font 'Impact', ([single]$bigSize), ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
  $sf = New-Object System.Drawing.StringFormat
  $sf.Alignment = [System.Drawing.StringAlignment]::Center
  $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
  $rect = New-Object System.Drawing.RectangleF ([single]($n * $bigW)), 0, ([single]$bigW), ([single]$bigH)
  $g.DrawString("$n", $font, $WHITE, $rect, $sf)
  $font.Dispose(); $sf.Dispose()
}
$g.Dispose(); Save-Layer $bmp 'big-q.png'

# Big colon: 13 x 80
$bmp, $g = New-Layer 13 $bigH
$g.FillEllipse($WHITE, 2, 23, 9, 9)
$g.FillEllipse($WHITE, 2, 49, 9, 9)
$g.Dispose(); Save-Layer $bmp 'col-q.png'

# Small text strip: cells 18 x 26
$smallChars = @('0','1','2','3','4','5','6','7','8','9')
$smallChars += 'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z'
# indices 0-35 above; 36 ':', 37 blank, 38 '.', 39 '%', 40 '-', 41 '/', 42 degree, 43 bullet, 44 comma
$smW = 18; $smH = 26
$smCount = 45
$bmp, $g = New-Layer ($smW * $smCount) $smH
$smSize = Fit-Font $g '8' 'Impact' ([System.Drawing.FontStyle]::Regular) 24 15 22
for ($n = 0; $n -lt $smCount; $n++) {
  $cx = $n * $smW + $smW / 2
  $cy = $smH / 2
  if ($n -lt 36) {
    $ch = $smallChars[$n]
    Draw-Centered $g $ch 'Impact' $smSize ([System.Drawing.FontStyle]::Regular) $cx $cy
  } elseif ($n -eq 36) {
    $g.FillRectangle($WHITE, [single]($cx - 2), 8, 4, 4)
    $g.FillRectangle($WHITE, [single]($cx - 2), 15, 4, 4)
  } elseif ($n -eq 38) {
    $g.FillEllipse($WHITE, [single]($cx - 2), 17, 4, 4)
  } elseif ($n -eq 39) {
    Draw-Centered $g '%' 'Arial' 20 ([System.Drawing.FontStyle]::Bold) $cx $cy
  } elseif ($n -eq 40) {
    $g.FillRectangle($WHITE, [single]($cx - 5), [single]($cy - 1.5), 10, 3)
  } elseif ($n -eq 41) {
    $g.DrawLine((New-Pen 2), [single]($cx + 3), 5, [single]($cx - 3), 21)
  } elseif ($n -eq 42) {
    $ring = New-Pen 2
    $g.DrawEllipse($ring, [single]($cx - 4), [single]($cy - 7), 8, 8)
    $ring.Dispose()
  } elseif ($n -eq 43) {
    $g.FillEllipse($WHITE, [single]($cx - 2.5), [single]($cy - 2.5), 5, 5)
  } elseif ($n -eq 44) {
    $g.FillEllipse($WHITE, [single]($cx - 2), 17, 4, 4)
    $g.FillEllipse($WHITE, [single]($cx - 1), 21, 3, 3)
  }
}
$g.Dispose(); Save-Layer $bmp 'small-q.png'

# Vertical digit strip: cells 24 x 18, glyph rotated 90 degrees clockwise.
$vW = 24; $vH = 18
$bmp, $g = New-Layer ($vW * 12) $vH
$vSize = Fit-Font $g '8' 'Impact' ([System.Drawing.FontStyle]::Regular) 24 20 16
for ($n = 0; $n -lt 10; $n++) {
  $state = $g.Save()
  $g.TranslateTransform([single]($n * $vW + $vW / 2), [single]($vH / 2))
  $g.RotateTransform(90)
  Draw-Centered $g "$n" 'Impact' $vSize ([System.Drawing.FontStyle]::Regular) 0 0
  $g.Restore($state)
}
# cell 10 = blank, cell 11 = dash
$g.FillRectangle($WHITE, [single](11 * $vW + 5), [single]($vH / 2 - 1.5), 14, 3)
$g.Dispose(); Save-Layer $bmp 'vnum-q.png'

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
