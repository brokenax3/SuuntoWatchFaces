# Renders the time digit images for the Dot Matrix face (white round dots on transparent background):
#   ../dig-q.png : strip of the digits 0-9, each cell 78 x 109 px (strip 780 x 109). The face shows one
#                  digit by sliding the strip inside a 78 x 109 window (left = -100% * digit).
#   ../col-q.png : the colon, 16 x 109 px. Tinted with the theme colour on the watch (class t-color).
#   ../bars-q.png: weekly-duration bar levels 0-5, each cell 23 x 58 px (strip 138 x 58).
# Dot grid: pitch 15.5 px, dot diameter 12 px. The face is scaled up ~1.15x from the first version.
param([double]$Pitch = 15.5, [double]$Dot = 12)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path $here

# 5x7 digits: 7 row values, 16 = leftmost column (same font as wf.html)
$digits = @(
  @(14, 17, 17, 17, 17, 17, 14), @(4, 12, 4, 4, 4, 4, 14), @(14, 17, 1, 2, 4, 8, 31),
  @(31, 2, 4, 2, 1, 17, 14), @(2, 6, 10, 18, 31, 2, 2), @(31, 16, 30, 1, 1, 17, 14),
  @(6, 8, 16, 30, 17, 17, 14), @(31, 1, 2, 4, 8, 8, 8), @(14, 17, 17, 14, 17, 17, 14),
  @(14, 17, 17, 15, 1, 2, 12)
)

function New-Canvas([int]$w, [int]$h) {
  $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.Clear([System.Drawing.Color]::Transparent)
  return @($bmp, $g)
}

function Add-Dot($g, [double]$cx, [double]$cy) {
  $r = $Dot / 2
  $g.FillEllipse([System.Drawing.Brushes]::White, [single]($cx - $r), [single]($cy - $r), [single]$Dot, [single]$Dot)
}

# digit strip: 5x7 dots in a 78 x 109 cell, first dot centre at (8, 8)
$cellW = 78; $cellH = 109; $o = 8
$bmp, $g = New-Canvas ($cellW * 10) $cellH
for ($n = 0; $n -lt 10; $n++) {
  for ($row = 0; $row -lt 7; $row++) {
    $v = $digits[$n][$row]
    for ($col = 0; $col -lt 5; $col++) {
      if ([Math]::Floor($v / [Math]::Pow(2, 4 - $col)) % 2 -eq 1) {
        Add-Dot $g ($n * $cellW + $o + $col * $Pitch) ($o + $row * $Pitch)
      }
    }
  }
}
$g.Dispose(); $bmp.Save((Join-Path $root 'dig-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()

# colon: 16 x 109, dots centred at x = 8
$bmp, $g = New-Canvas 16 $cellH
Add-Dot $g 8 ($o + 2 * $Pitch)
Add-Dot $g 8 ($o + 4 * $Pitch)
$g.Dispose(); $bmp.Save((Join-Path $root 'col-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
# weekly bars: strip of 6 cells (level 0..5 lit dots from the bottom), each cell 23 x 58 px:
# 2 dots wide x 5 dots high, pitch 11.5 px, dot 8.6 px, first dot centre at (5.75, 6).
# Unlit dots are drawn at 22% opacity so the empty LED grid stays faintly visible. Tinted with the
# theme colour on the watch (class t-color).
$bp = 11.5; $bd = 8.6; $bw = 23; $bh = 58; $bx = 5.75; $by = 6; $levels = 5
$bmp, $g = New-Canvas ($bw * ($levels + 1)) $bh
$faint = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(56, 255, 255, 255))
for ($lv = 0; $lv -le $levels; $lv++) {
  for ($row = 0; $row -lt $levels; $row++) {        # row 0 = top
    $on = ($levels - $row) -le $lv
    for ($col = 0; $col -lt 2; $col++) {
      $cx = $lv * $bw + $bx + $col * $bp; $cy = $by + $row * $bp; $r = $bd / 2
      $brush = if ($on) { [System.Drawing.Brushes]::White } else { $faint }
      $g.FillEllipse($brush, [single]($cx - $r), [single]($cy - $r), [single]$bd, [single]$bd)
    }
  }
}
$faint.Dispose(); $g.Dispose(); $bmp.Save((Join-Path $root 'bars-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
# the same levels with only the lit dots (barl-q.png): drawn in the theme colour over a grey bars-q.png
$bmp, $g = New-Canvas ($bw * ($levels + 1)) $bh
for ($lv = 0; $lv -le $levels; $lv++) {
  for ($row = $levels - $lv; $row -lt $levels; $row++) {
    for ($col = 0; $col -lt 2; $col++) {
      $cx = $lv * $bw + $bx + $col * $bp; $cy = $by + $row * $bp; $r = $bd / 2
      $g.FillEllipse([System.Drawing.Brushes]::White, [single]($cx - $r), [single]($cy - $r), [single]$bd, [single]$bd)
    }
  }
}
$g.Dispose(); $bmp.Save((Join-Path $root 'barl-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
# small characters: strip of 39 cells, each 33 x 45 px (5x7 dots, pitch 6.2 px, dot 4.8 px, first dot
# centre at (4.1, 3.9)). Cells: 0-9 = digits, 10-35 = A-Z, 36 = ':', 37 = blank, 38 = footprints icon.
# White; tinted on the watch by the class of each window (t-color, t-base or c-grey).
$letters = [ordered]@{
  'A' = @(14, 17, 17, 31, 17, 17, 17); 'B' = @(30, 17, 17, 30, 17, 17, 30); 'C' = @(14, 17, 16, 16, 16, 17, 14)
  'D' = @(28, 18, 17, 17, 17, 18, 28); 'E' = @(31, 16, 16, 30, 16, 16, 31); 'F' = @(31, 16, 16, 30, 16, 16, 16)
  'G' = @(14, 17, 16, 23, 17, 17, 15); 'H' = @(17, 17, 17, 31, 17, 17, 17); 'I' = @(14, 4, 4, 4, 4, 4, 14)
  'J' = @(7, 2, 2, 2, 2, 18, 12);      'K' = @(17, 18, 20, 24, 20, 18, 17); 'L' = @(16, 16, 16, 16, 16, 16, 31)
  'M' = @(17, 27, 21, 21, 17, 17, 17); 'N' = @(17, 17, 25, 21, 19, 17, 17); 'O' = @(14, 17, 17, 17, 17, 17, 14)
  'P' = @(30, 17, 17, 30, 16, 16, 16); 'Q' = @(14, 17, 17, 17, 21, 18, 13); 'R' = @(30, 17, 17, 30, 20, 18, 17)
  'S' = @(15, 16, 16, 14, 1, 1, 30);   'T' = @(31, 4, 4, 4, 4, 4, 4);       'U' = @(17, 17, 17, 17, 17, 17, 14)
  'V' = @(17, 17, 17, 17, 17, 10, 4);  'W' = @(17, 17, 17, 21, 21, 21, 10); 'X' = @(17, 17, 10, 4, 10, 17, 17)
  'Y' = @(17, 17, 17, 10, 4, 4, 4);    'Z' = @(31, 1, 2, 4, 8, 16, 31)
}
$cells = @()
foreach ($d in $digits) { $cells += , $d }
foreach ($k in $letters.Keys) { $cells += , $letters[$k] }
$cells += , @(0, 0, 4, 0, 4, 0, 0)          # ':'
$cells += , @(0, 0, 0, 0, 0, 0, 0)          # blank
$cells += , @(4, 0, 14, 21, 4, 10, 17)     # steps icon: walking figure (head, arms, legs)
$sp = 6.2; $sd = 4.8; $cw = 33; $ch = 45; $sx = 4.1; $sy = 3.9
$bmp, $g = New-Canvas ($cw * $cells.Count) $ch
for ($n = 0; $n -lt $cells.Count; $n++) {
  for ($row = 0; $row -lt 7; $row++) {
    $v = $cells[$n][$row]
    for ($col = 0; $col -lt 5; $col++) {
      if ([Math]::Floor($v / [Math]::Pow(2, 4 - $col)) % 2 -eq 1) {
        $cx = $n * $cw + $sx + $col * $sp; $cy = $sy + $row * $sp; $r = $sd / 2
        $g.FillEllipse([System.Drawing.Brushes]::White, [single]($cx - $r), [single]($cy - $r), [single]$sd, [single]$sd)
      }
    }
  }
}
$g.Dispose(); $bmp.Save((Join-Path $root 'sm-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()

# chart caption characters: strip of 40 cells, each 23 x 32 px (5x7 dots, pitch 4.6 px, dot 3.2 px, first dot
# centre at (2.3, 2.2), advance 27 px per character). Cells: 0-9 = digits, 10-35 = A-Z, 36 = blank,
# 37 = walking figure, 38 = minus, 39 = degree sign.
$xcells = $cells[0..35] + , @(0, 0, 0, 0, 0, 0, 0)
$xcells += , $cells[38]
$xcells += , @(0, 0, 0, 14, 0, 0, 0)        # -
$xcells += , @(12, 18, 12, 0, 0, 0, 0)      # degree sign
$xp = 4.6; $xd = 3.2; $xw = 23; $xh = 32; $xx = 2.3; $xy = 2.2
$bmp, $g = New-Canvas ($xw * $xcells.Count) $xh
for ($n = 0; $n -lt $xcells.Count; $n++) {
  for ($row = 0; $row -lt 7; $row++) {
    $v = $xcells[$n][$row]
    for ($col = 0; $col -lt 5; $col++) {
      if ([Math]::Floor($v / [Math]::Pow(2, 4 - $col)) % 2 -eq 1) {
        $cx = $n * $xw + $xx + $col * $xp; $cy = $xy + $row * $xp; $r = $xd / 2
        $g.FillEllipse([System.Drawing.Brushes]::White, [single]($cx - $r), [single]($cy - $r), [single]$xd, [single]$xd)
      }
    }
  }
}
$g.Dispose(); $bmp.Save((Join-Path $root 'xs-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()

# weather icons: strip of 10 cells, each 32 x 32 px (7x7 dots, pitch 4.6 px, dot 3.2 px, first dot centre (2.2, 2.2)).
# Cells 0-8 = Suunto weather types (/Weather/Current/ValidWeatherData.weatherType), 9 = no data.
# Row values: 7 bits, 64 = leftmost column.
$wx = @(
  @(8, 34, 28, 93, 28, 34, 8),            # 0 clear sky: sun with rays
  @(32, 112, 38, 15, 63, 127, 0),         # 1 few clouds: small sun behind a cloud
  @(0, 0, 24, 62, 127, 127, 0),           # 2 scattered clouds: one cloud
  @(0, 6, 15, 48, 124, 126, 0),           # 3 broken clouds: two clouds
  @(24, 62, 127, 127, 0, 36, 0),          # 4 shower rain: cloud, a few drops
  @(24, 62, 127, 127, 0, 85, 85),         # 5 rain: cloud, many drops
  @(24, 62, 127, 127, 12, 24, 8),         # 6 thunderstorm: cloud + lightning bolt
  @(8, 42, 28, 127, 28, 42, 8),           # 7 snow: snowflake
  @(0, 127, 0, 127, 0, 127, 0),           # 8 mist: horizontal lines
  @(0, 0, 0, 54, 0, 0, 0)                 # 9 no data: dashes
)
$bmp, $g = New-Canvas (32 * $wx.Count) 32
for ($n = 0; $n -lt $wx.Count; $n++) {
  for ($row = 0; $row -lt 7; $row++) {
    $v = $wx[$n][$row]
    for ($col = 0; $col -lt 7; $col++) {
      if ([Math]::Floor($v / [Math]::Pow(2, 6 - $col)) % 2 -eq 1) {
        $cx = $n * 32 + 2.2 + $col * 4.6; $cy = 2.2 + $row * 4.6; $r = 1.6
        $g.FillEllipse([System.Drawing.Brushes]::White, [single]($cx - $r), [single]($cy - $r), [single]3.2, [single]3.2)
      }
    }
  }
}
$g.Dispose(); $bmp.Save((Join-Path $root 'wx-q.png'), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
"wrote dig, col, bars, barl, sm, xs and wx images in $root"