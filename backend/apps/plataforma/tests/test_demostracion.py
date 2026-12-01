from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from rest_framework.test import APIClient

from apps.plataforma import models as m
from apps.usuarios.models import Usuario


class DemostracionTests(TestCase):
    def test_escenarios_ampliados_repetibles_y_sin_cola(self):
        base = connection.settings_dict["NAME"]
        self.assertTrue(base.startswith("test_"))
        modelos = (Usuario, m.Campana, m.ContenidoInstitucional, m.Referido, m.Conversion,
                   m.Canje, m.Inscripcion, m.Comentario, m.ReporteComunidad, m.Ganador, m.GastoCampana)
        call_command("poblar_demostracion", base=base, ampliada=True, stdout=StringIO())
        conteos = [modelo.objects.count() for modelo in modelos]
        call_command("poblar_demostracion", base=base, ampliada=True, stdout=StringIO())
        self.assertEqual(conteos, [modelo.objects.count() for modelo in modelos])
        self.assertEqual(m.Referido.objects.count(), 36)
        self.assertEqual(m.Notificacion.objects.filter(evento="DEMO_ESCENARIOS").count(), 18)
        sorteo = m.Sorteo.objects.get(nombre="Demo · Gala cooperativa con resultados")
        self.assertEqual(sorteo.estado, "EJECUTADO")
        self.assertEqual(m.Ganador.objects.filter(sorteo=sorteo, es_suplente=False).count(), 2)
        self.assertEqual(m.Ganador.objects.filter(sorteo=sorteo, es_suplente=True).count(), 1)
        self.assertEqual(len(sorteo.evidencia["elegibles"]), 6)
        self.assertEqual(m.ReporteComunidad.objects.filter(resuelto_en__isnull=False).count(), 3)
        self.assertEqual(set(m.Canje.objects.values_list("estado", flat=True)),
                         {"PENDIENTE", "APROBADA", "ENTREGADA", "RECHAZADA"})
        self.assertFalse(m.EnvioNotificacion.objects.exists())
        self.assertFalse(m.SolicitudContacto.objects.exists())
        cliente = APIClient()
        cliente.force_authenticate(Usuario.objects.get(username="pjl_demo_sofia"))
        ruta = "/api/plataforma/negocio/campanas/"
        self.assertIn("Demo · Finanzas para jóvenes", [x["nombre"] for x in cliente.get(ruta).data["resultados"]])
        cliente.force_authenticate(Usuario.objects.get(username="pjl_demo_mateo"))
        self.assertNotIn("Demo · Finanzas para jóvenes", [x["nombre"] for x in cliente.get(ruta).data["resultados"]])

    def test_carga_repetible_visible_y_sin_envios(self):
        base = connection.settings_dict["NAME"]
        self.assertTrue(base.startswith("test_"))
        for _ in range(2):
            call_command("poblar_demostracion", base=base, stdout=StringIO())

        socio_demo = Usuario.objects.get(username="pjl_catalogo_demo")
        self.assertFalse(socio_demo.has_usable_password())
        cliente = APIClient()
        cliente.force_authenticate(socio_demo)
        for recurso in ("campanas", "capacitaciones", "talleres", "juegos", "retos",
                        "convenios", "beneficios", "sorteos", "comunidad"):
            with self.subTest(recurso=recurso):
                respuesta = cliente.get(f"/api/plataforma/negocio/{recurso}/")
                self.assertEqual(respuesta.status_code, 200, respuesta.data)
                self.assertEqual(len(respuesta.data["resultados"]), 1)
        self.assertEqual(len(cliente.get("/api/plataforma/publicaciones/").data), 3)
        self.assertEqual(m.Certificado.objects.count(), 1)
        self.assertEqual(m.ParticipacionSorteo.objects.count(), 1)
        self.assertFalse(m.EnvioNotificacion.objects.exists())
        self.assertFalse(m.SolicitudContacto.objects.exists())
