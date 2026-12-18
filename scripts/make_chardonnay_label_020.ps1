param(
    [Parameter(Mandatory=$true)][string]$SourceDirectory,
    [Parameter(Mandatory=$true)][string]$OutputDirectory
)
Add-Type -AssemblyName System.Drawing
[void](New-Item -ItemType Directory -Path $OutputDirectory -Force)
$fontFamily = New-Object System.Drawing.FontFamily 'Garamond'
$style = [System.Drawing.FontStyle]::Italic
$format = [System.Drawing.StringFormat]::GenericTypographic
$format.Alignment = [System.Drawing.StringAlignment]::Center
$font = New-Object System.Drawing.Font $fontFamily, 215, $style, ([System.Drawing.GraphicsUnit]::Pixel)
try {
    foreach ($item in @(
        @{ Name='InkMask'; Background=[System.Drawing.Color]::Black; Ink=[System.Drawing.Color]::White },
        @{ Name='Artwork'; Background=[System.Drawing.ColorTranslator]::FromHtml('#f2ead8'); Ink=[System.Drawing.ColorTranslator]::FromHtml('#322a23') }
    )) {
        $source = Join-Path $SourceDirectory ("Cavallo_" + $item.Name + ".png")
        $original = [System.Drawing.Bitmap]::FromFile($source)
        $bitmap = New-Object System.Drawing.Bitmap $original.Width,$original.Height
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
        $graphics.DrawImageUnscaled($original,0,0)
        $original.Dispose()
        $graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        $background = New-Object System.Drawing.SolidBrush $item.Background
        $brush = New-Object System.Drawing.SolidBrush $item.Ink
        $sx = $bitmap.Width/860
        $sy = $bitmap.Height/900
        $graphics.FillRectangle($background,[single](100*$sx),[single](620*$sy),[single](660*$sx),[single](85*$sy))
        $ascent = $fontFamily.GetCellAscent($style)/$fontFamily.GetEmHeight($style)*$font.Size
        $baseline = 685*$sy
        $graphics.DrawString('Chardonnay',$font,$brush,[single]($bitmap.Width/2),[single]($baseline-$ascent),$format)
        $graphics.Dispose()
        $background.Dispose()
        $brush.Dispose()
        $file = Join-Path $OutputDirectory ("Cavallo_Chardonnay_" + $item.Name + ".png")
        $bitmap.Save($file,[System.Drawing.Imaging.ImageFormat]::Png)
        $bitmap.Dispose()
    }
} finally {
    $font.Dispose()
    $format.Dispose()
    $fontFamily.Dispose()
}
