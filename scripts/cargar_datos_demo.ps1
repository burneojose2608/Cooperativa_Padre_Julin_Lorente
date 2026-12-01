<#
.SYNOPSIS
    Carga reproducible e idempotente de datos sintéticos ampliados para demostración local.
.DESCRIPTION
    Actualiza el esquema aditivamente (sin repetir scripts iniciales) y ejecuta
    `poblar_demostracion --base <db> --ampliada` para poblar usuarios, referidos,
    campañas, capacitaciones, certificados, talleres, juegos (TRIVIA, VERDADERO_FALSO,
    EMPAREJAR), retos, sorteos, beneficios, canjes, convenios de bienestar, contenidos
    y comunidad.
.EXAMPLE
    .\scripts\cargar_datos_demo.ps1
    .\scripts\cargar_datos_demo.ps1 -Base cooperativa_db
#>
param(
    [string]$Base = "cooperativa_db"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root

try {
    $python = Join-Path $root ".venv\Scripts\python.exe"
    if (-not (Test-Path $python)) {
        $python = "python"
    }

    Write-Host "1/3 Verificando esquema aditivo en '$Base'..." -ForegroundColor Cyan
    & $python backend/manage.py actualizar_plataforma

    Write-Host "2/3 Cargando datos sintéticos ampliados (idempotente) en '$Base'..." -ForegroundColor Cyan
    & $python backend/manage.py poblar_demostracion --base $Base --ampliada

    Write-Host "3/3 Resumen de registros disponibles en '$Base':" -ForegroundColor Cyan
    & $python backend/manage.py shell -c @"
from apps.usuarios.models import Usuario, Socio
from apps.plataforma import models as m
resumen = [
    ('Usuarios', Usuario.objects.count()),
    ('Socios', Socio.objects.count()),
    ('Campañas', m.Campana.objects.count()),
    ('Referidos', m.Referido.objects.count()),
    ('Conversiones', m.Conversion.objects.count()),
    ('Capacitaciones', m.Capacitacion.objects.count()),
    ('Certificados', m.Certificado.objects.count()),
    ('Talleres', m.Taller.objects.count()),
    ('Juegos', m.Juego.objects.count()),
    ('Retos', m.Reto.objects.count()),
    ('Sorteos', m.Sorteo.objects.count()),
    ('Beneficios', m.Beneficio.objects.count()),
    ('Canjes', m.Canje.objects.count()),
    ('Convenios bienestar', m.Convenio.objects.count()),
    ('Contenidos', m.ContenidoInstitucional.objects.count()),
    ('Publicaciones comunidad', m.Publicacion.objects.count()),
    ('Niveles', m.Nivel.objects.count()),
    ('Insignias', m.Insignia.objects.count()),
    ('Movimientos de puntos', m.MovimientoPuntos.objects.count()),
]
for k, v in resumen:
    print(f'  - {k:<26}: {v}')
"@
    Write-Host "Carga completada. Puedes volver a ejecutar este script sin duplicar registros." -ForegroundColor Green
} finally {
    Pop-Location
}
