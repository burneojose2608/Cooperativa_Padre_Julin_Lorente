#!/usr/bin/env bash
# Carga reproducible e idempotente de datos sintéticos ampliados para demostración local.
# Uso: ./scripts/cargar_datos_demo.sh [cooperativa_db]
set -euo pipefail

BASE="${1:-cooperativa_db}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ -x "$ROOT_DIR/.venv/bin/python" ]; then
  PYTHON="$ROOT_DIR/.venv/bin/python"
elif [ -x "$ROOT_DIR/.venv/Scripts/python.exe" ]; then
  PYTHON="$ROOT_DIR/.venv/Scripts/python.exe"
else
  PYTHON="python3"
fi

echo "1/3 Verificando esquema aditivo en '$BASE'..."
"$PYTHON" backend/manage.py actualizar_plataforma

echo "2/3 Cargando datos sintéticos ampliados (idempotente) en '$BASE'..."
"$PYTHON" backend/manage.py poblar_demostracion --base "$BASE" --ampliada

echo "3/3 Resumen de registros disponibles en '$BASE':"
"$PYTHON" backend/manage.py shell -c "
from apps.usuarios.models import Usuario, Socio
from apps.plataforma import models as m
for k, v in [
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
]:
    print(f'  - {k:<26}: {v}')
"
echo "Carga completada. Puedes volver a ejecutar este script sin duplicar registros."
