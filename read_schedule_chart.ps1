# Reads a Pandora "Schedule - Visibility Check" chart PNG and writes every row's observing span as JSON.
# The row labels cannot be read by code: list them, top to bottom, one per line, exactly as on the chart
# (e.g. "0001 / GJ_3470b") in schedule_labels\<png name>.txt. The chart's date range comes from the file
# name (...-VF-YYYYMMDD-EX-YYYYMMDD-Rnnn...). Row kind comes from the row background colour:
# main target (light blue), occultation override (pink), non-main target (light green).
# Charts without dates in the file name (e.g. the multi-week "science calendar"): pass -GridStart with the date of the
# first labelled vertical gridline (e.g. 2026-12-29); the time scale is then calibrated from the daily gridlines.
# Bars are measured in the upper part of each row (the science calendar puts priority in the upper half, roll below).
# Usage: powershell -File read_schedule_chart.ps1 -Png <chart.png> [-GridStart yyyy-mm-dd] [-Labels <txt>] [-Out <json>]
param([Parameter(Mandatory)][string]$Png,[string]$GridStart,[string]$Revision='(no revision)',[string]$Labels,[string]$Out)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$Png=(Resolve-Path $Png).Path
$base=[IO.Path]::GetFileNameWithoutExtension($Png)
if(-not $Labels){$Labels=Join-Path $PSScriptRoot "schedule_labels\$base.txt"}
if(-not $Out){$Out=Join-Path $PSScriptRoot "schedule_labels\$base.json"}
$from=$null;$to=$null;$rev=$Revision
if($base -match 'VF-(\d{8})-EX-(\d{8})-(R\d+)'){$from=[datetime]::ParseExact($Matches[1],'yyyyMMdd',$null); $to=[datetime]::ParseExact($Matches[2],'yyyyMMdd',$null); $rev=$Matches[3]}
elseif(-not $GridStart){throw "File name has no VF-yyyymmdd-EX-yyyymmdd-Rnnn part: pass -GridStart (date of the first labelled gridline)"}
$names=[IO.File]::ReadAllLines($Labels,[Text.Encoding]::UTF8)|Where-Object{$_.Trim()}
$bmp=[System.Drawing.Bitmap]::FromFile($Png); $W=$bmp.Width; $H=$bmp.Height
function Test-Black($c){($c.R+$c.G+$c.B) -lt 150}
# plot frame: the long vertical axis lines
function Find-Axis($xa,$xb){for($x=$xa;$x -ne $xb;$x+=[math]::Sign($xb-$xa)){$n=0;for($k=1;$k -le 40;$k++){if(Test-Black $bmp.GetPixel($x,[int]($H*(0.15+0.7*$k/40)))){$n++}};if($n -ge 38){return $x}};throw 'axis not found'}
$left=Find-Axis ([int]($W*0.15)) ([int]($W*0.5))
while(Test-Black $bmp.GetPixel($left+1,[int]($H/2))){$left++}
$right=Find-Axis ($left+50) ($W-1)   # first long vertical line right of the left axis (not a colour bar further right)
while(Test-Black $bmp.GetPixel($left+1,[int]($H/2))){$left++}
while(Test-Black $bmp.GetPixel($right-1,[int]($H/2))){$right--}
$runs=@();$inR=$false
for($y=0;$y -lt $H;$y++){$b=Test-Black $bmp.GetPixel($left+2,$y);if($b -and -not $inR){$s=$y;$inR=$true}elseif(-not $b -and $inR){$runs+=,@($s,($y-1));$inR=$false}}
# keep only full-width horizontal lines (frame top/bottom, visit separators), not tick marks
$runs=@($runs|Where-Object{$m=$_[0]+1;(Test-Black $bmp.GetPixel($left+40,$m)) -and (Test-Black $bmp.GetPixel($right-40,$m))})
$top=$runs[0][1]; $bot=$runs[-1][0]
$rh=($bot-$top)/$names.Count
$x0=$left+1; $x1=$right-1
if($GridStart){
  # daily gridlines: light pixels that differ from the row background, present in most rows
  $cnt=New-Object int[] ($W)
  for($i=0;$i -lt $names.Count;$i++){$y=[int]($top+($i+0.5)*$rh);$bgc=$bmp.GetPixel($x0+5,$y)
    for($x=$x0+3;$x -le $x1-3;$x++){$c=$bmp.GetPixel($x,$y);$m=[math]::Min($c.R,[math]::Min($c.G,$c.B))
      if($m -gt 195 -and $m -lt 226 -and ([math]::Abs($c.R-$bgc.R)+[math]::Abs($c.G-$bgc.G)+[math]::Abs($c.B-$bgc.B)) -gt 15){$cnt[$x]++}}}
  $gx=@();$run=@()
  for($x=$x0+3;$x -le $x1-3;$x++){if($cnt[$x] -gt $names.Count*0.5){$run+=$x}elseif($run.Count){$gx+=($run|Measure-Object -Average).Average;$run=@()}}
  if($gx.Count -lt 2){throw "found $($gx.Count) gridlines"}
  $pxd=($gx[-1]-$gx[0])/($gx.Count-1); $g0=[datetime]::Parse($GridStart)
  foreach($k in 1..($gx.Count-1)){if([math]::Abs($gx[$k]-$gx[$k-1]-$pxd) -gt 3){throw "gridlines not evenly spaced: $($gx -join ',')"}}
  $from=$g0.AddDays(($x0-$gx[0])/$pxd); $to=$g0.AddDays(($x1+1-$gx[0])/$pxd)
  "gridlines: $($gx.Count), $([math]::Round($pxd,1)) px/day, first at x=$([math]::Round($gx[0],1))"
}
$span=($to-$from).TotalDays
# legend box (top right) overlaps the first rows: find its left edge and skip it
$legL=$x1; $ly=[int]($top+$rh*0.5)
for($x=$x1-5;$x -gt $x0+($x1-$x0)/2;$x--){$c=$bmp.GetPixel($x,$ly);if($c.R -gt 244 -and $c.G -gt 244 -and $c.B -gt 244){$legL=$x}}
$rows=@()
for($i=0;$i -lt $names.Count;$i++){
  $y=[int]($top+($i+0.3)*$rh); $bg=@{}; $first=$null; $last=$null; $nb=0
  for($x=$x0+2;$x -le $x1-2;$x++){
    $c=$bmp.GetPixel($x,$y); $m=[math]::Min($c.R,[math]::Min($c.G,$c.B))
    if($m -gt 190){ if($x -lt $legL -or $y -gt $top+$rh*10){$k="$($c.R),$($c.G),$($c.B)";$bg[$k]++} }
    elseif($m -lt 160 -and ($x -lt $legL -or $y -gt $top+$rh*10)){ if($null -eq $first){$first=$x}; $last=$x; $nb++ }
  }
  $mode=($bg.GetEnumerator()|Sort-Object Value -Descending|Select-Object -First 1).Key.Split(',')|ForEach-Object{[int]$_}
  $kind= if($mode[0] -gt 250 -and $mode[1] -lt 235){'occultation'} elseif($mode[2] -gt $mode[1]){'main'} else {'nonmain'}
  $lab=$names[$i].Trim(); $v=''; $nm=$lab
  if($lab -match '^\s*(\d+)\s*/\s*(.+)$'){$v=$Matches[1];$nm=$Matches[2].Trim()}
  $o=[ordered]@{visit=$v;chart=$nm;kind=$kind}
  if($null -ne $first){
    $o.start=$from.AddDays(($first-$x0)/($x1-$x0)*$span).ToString("yyyy-MM-ddTHH:mm:00Z")
    $o.end=$from.AddDays(($last+1-$x0)/($x1-$x0)*$span).ToString("yyyy-MM-ddTHH:mm:00Z")
    $o.toChartEnd=(($x1-$last) -lt 8)
  }
  $rows+=[pscustomobject]$o
}
$bmp.Dispose()
$res=[ordered]@{chart=$base;revision=$rev;from=$from.ToString('yyyy-MM-ddTHH:mm:00Z');to=$to.ToString('yyyy-MM-ddTHH:mm:00Z');minutesPerPixel=[math]::Round($span*1440/($x1-$x0),2);rows=$rows}
[IO.File]::WriteAllText($Out,($res|ConvertTo-Json -Depth 5),(New-Object Text.UTF8Encoding $false))
"frame x $left-$right, y $top-$bot, $($names.Count) rows, $([math]::Round($span*1440/($x1-$x0),2)) min/px -> $Out"
$rows|ForEach-Object{"{0} {1,-26} {2,-11} {3} {4}" -f $_.visit,$_.chart,$_.kind,$_.start,$_.end}
