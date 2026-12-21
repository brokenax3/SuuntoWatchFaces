# Builds preview.html from template.html using the onLoad code in ../wf.html, then
# optionally screenshots it with headless Edge:  .\make-mockup.ps1 -Screenshot out.png
param([string]$Screenshot, [string]$Theme)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$wf = [IO.File]::ReadAllText((Join-Path $here '..\wf.html'))
$m = [regex]::Match($wf, '(?s)onLoad="(.*?)"\s*onActivate=')
if (-not $m.Success) { throw 'onLoad block not found in wf.html' }
$code = $m.Groups[1].Value.Replace('&gt;', '>').Replace('&lt;', '<').Replace('&amp;', '&').Replace('{SETTING_TIME_24H}', '0').Replace('{APP_UNIT_TEMPERATURE_METRIC}', '1')
$tpl = [IO.File]::ReadAllText((Join-Path $here 'template.html'))
$out = Join-Path $here 'preview.html'
[IO.File]::WriteAllText($out, $tpl.Replace('/*WFCODE*/', $code), (New-Object Text.UTF8Encoding $false))
"wrote $out"
if ($Screenshot) {
  $edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
  $uri = ([Uri]$out).AbsoluteUri; if ($Theme) { $uri += "#$Theme" }
  $p = Start-Process -FilePath $edge -ArgumentList @('--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=466,466', "--screenshot=`"$Screenshot`"", $uri) -Wait -PassThru
  "edge exit $($p.ExitCode)"
}
