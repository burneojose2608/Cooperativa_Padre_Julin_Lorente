"""Escenarios sintéticos con claves estables para la base de demostración."""

from datetime import date, timedelta
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from django.core.management.base import CommandError
from django.utils import timezone

from apps.plataforma import models as m, negocio as n
from apps.usuarios.models import PadronPrueba, Socio, Usuario
from apps.usuarios.repositories import RolRepository
from apps.usuarios.services.codigos_socio import ServicioSocios


TEMAS = (
    ("Ahorrar en familia", "Educación financiera", "Fija una meta familiar y separa un aporte cada semana."),
    ("Compras planificadas", "Consumo responsable", "Compara el costo total y prioriza los gastos necesarios."),
    ("Seguridad digital", "Seguridad", "Verifica el remitente antes de compartir información."),
    ("Primer emprendimiento", "Emprendimiento", "Distingue los costos fijos de los variables."),
    ("Fondo de emergencia", "Bienestar", "Reserva dinero para imprevistos antes de aumentar tus gastos."),
    ("Crédito responsable", "Educación financiera", "Compara la cuota y el costo total antes de decidir."),
    ("Ahorro para estudios", "Comunidad", "Divide una meta anual en aportes mensuales."),
    ("Finanzas para jóvenes", "Educación financiera", "Revisa tus ingresos y gastos antes de asumir cuotas."),
)
PREGUNTAS = [
    {"enunciado": "¿Qué ayuda a cumplir una meta de ahorro?", "opciones": ["Planificar aportes", "Ignorar el presupuesto"], "correcta": 0},
    {"enunciado": "¿Qué conviene revisar antes de pagar?", "opciones": ["El costo total", "Solo el anuncio"], "correcta": 0},
]


def cuenta_demo(indice, alias, rol=None, estado=Usuario.ACTIVA):
    cedula = f"99000003{indice:02d}"
    correo = f"{alias}@escenarios.pjl.example.test"
    cuenta, nueva = Usuario.objects.get_or_create(username=f"pjl_demo_{alias}", defaults={
        "cedula": cedula, "correo": correo, "nombre": alias.capitalize(), "apellido": "Demostración",
        "telefono": f"09000003{indice:02d}", "password": "!", "estado": estado,
        "fecha_nacimiento": date(2004 if alias == "sofia" else 1992, 5, 10),
    })
    if (cuenta.cedula, cuenta.correo) != (cedula, correo):
        raise CommandError(f"El usuario de demostración {cuenta.username} está ocupado.")
    if nueva and rol:
        RolRepository.asignar(cuenta, RolRepository.obtener_por_nombre(rol))
    return cuenta


def poblar_escenarios(obtener, autor, hoy, fin):
    ahora = timezone.now()
    perfiles = [cuenta_demo(i, alias, "Socio") for i, alias in enumerate(
        ("sofia", "mateo", "lucia", "nicolas", "elena", "daniel"), start=1)]
    socios = [Socio.objects.get_or_create(usuario=cuenta, defaults={
        "codigo_socio": ServicioSocios.generar_codigo_socio(), "validado_en": ahora, "alias": cuenta.nombre,
        "ranking_publico": True,
    })[0] for cuenta in perfiles]
    admin = cuenta_demo(7, "operaciones", n.ADMIN)
    for indice, alias, activo in ((8, "pendiente", True), (9, "inactiva", False)):
        cuenta = cuenta_demo(indice, alias)
        PadronPrueba.objects.get_or_create(cedula=cuenta.cedula, defaults={"activo": activo})
    cuenta_demo(10, "general")
    cuenta_demo(11, "suspendida", estado=Usuario.SUSPENDIDA)

    cursos, campanas, beneficios = [], [], []
    for i, (tema, categoria, texto) in enumerate(TEMAS):
        estado_contenido = ("PUBLICADO",) * 5 + ("BORRADOR", "PUBLICADO", "RETIRADO")
        obtener(m.ContenidoInstitucional, "titulo", tema, autor=autor, tipo="ANUNCIO" if i % 2 else "NOTICIA",
                categoria=categoria, cuerpo=texto, estado=estado_contenido[i],
                desde=hoy + timedelta(days=15) if i == 6 else hoy, hasta=fin)
        campanas.append(obtener(
            m.Campana, "nombre", tema, creado_por=autor, tipo="REFERIDOS",
            objetivo=texto, meta=10 + i * 5, incentivos="Puntos por conversión confirmada",
            condiciones="Actividad de demostración para socios.", inicio=hoy - timedelta(days=7), fin=fin,
            estado=("ACTIVA", "ACTIVA", "ACTIVA", "ACTIVA", "BORRADOR", "SUSPENDIDA", "FINALIZADA", "ACTIVA")[i],
            segmentacion={"RANGO_EDAD": [18, 25]} if i == 7 else {},
        ))
        curso = obtener(m.Capacitacion, "titulo", tema, modalidad="VIRTUAL", descripcion=texto,
                       estado="PUBLICADA" if i < 6 else ("BORRADOR" if i == 6 else "RETIRADA"),
                       duracion=1 + i % 3, requisitos="Ser socio activo.")
        for orden, titulo in enumerate(("Conceptos básicos", "Aplicación práctica", "Plan de acción"), start=1):
            m.ModuloCapacitacion.objects.get_or_create(capacitacion=curso, orden=orden, defaults={"titulo": titulo})
        m.Evaluacion.objects.get_or_create(capacitacion=curso, defaults={
            "nota_minima": 60, "max_intentos": 2, "preguntas": PREGUNTAS,
        })
        cursos.append(curso)
        taller = obtener(m.Taller, "titulo", tema, fecha=ahora + timedelta(days=-7 if i == 4 else 4 + 3 * i), cupo=1 + 5 * i,
                modalidad="PRESENCIAL" if i % 2 else "VIRTUAL", lugar="Sala de demostración",
                estado={4: "REALIZADO", 6: "CANCELADO"}.get(i, "PROGRAMADO"), duracion=2)
        if i in (0, 4):
            for socio in socios[:1 if i == 0 else 4]:
                asistencia, nueva = m.AsistenciaTaller.objects.get_or_create(
                    taller=taller, socio=socio, defaults={"asistio": i == 4},
                )
                if nueva and asistencia.asistio:
                    n.acreditar(socio, "TALLER", asistencia.pk)
        juego = obtener(m.Juego, "nombre", tema, tipo="TRIVIA" if i % 2 else "VERDADERO_FALSO",
                estado="ACTIVO" if i < 6 else "INACTIVO", max_intentos=2,
                instrucciones=texto, preguntas=PREGUNTAS)
        if i in (2, 3) and not m.Partida.objects.filter(juego=juego, socio=socios[0]).exists():
            for respuestas in ([[0, 0]] if i == 2 else [[1, 1], [1, 1]]):
                partida = n.iniciar_partida(perfiles[0], juego.pk)
                n.finalizar_partida(perfiles[0], partida.pk, respuestas)
        obtener(m.Reto, "objetivo", tema, meta=1 + i % 3, inicio=hoy - timedelta(days=1), fin=fin,
                actividad=("CAPACITACION", "JUEGO", "TALLER")[i % 3])
        convenio = obtener(m.Convenio, "entidad", tema, tipo="EDUCACION",
                           vigencia=hoy - timedelta(days=1) if i == 6 else fin,
                           descripcion=texto, condiciones="Convenio sintético", beneficio="Recursos educativos")
        beneficios.append(obtener(
            m.Beneficio, "nombre", f"Kit de {tema.lower()}", convenio=convenio, costo_puntos=30 + i * 15,
            stock=0 if i == 5 else 10, descripcion=texto, condiciones="Canje de demostración.",
            desde=hoy, hasta=fin, activo=i != 7,
        ))
        obtener(m.Sorteo, "nombre", tema, campana=campanas[0], premio=f"Kit de {tema.lower()}",
                condiciones="Participación de demostración", origen="CAPACITACION",
                fecha=ahora + timedelta(days=28 + i), estado="ACTIVO" if i < 4 else "BORRADOR")
        if i < 4:
            m.GastoCampana.objects.get_or_create(campana=campanas[i], concepto="Demo · Material de difusión",
                                                defaults={"fecha": hoy, "importe": Decimal(20 + 10 * i)})

        cuenta = perfiles[i % len(perfiles)]
        mensaje = f"Demo · {tema}: {texto} ¿Qué les ha funcionado a ustedes?"
        publicacion, _ = m.Publicacion.objects.get_or_create(usuario=cuenta, texto=mensaje)
        for desfase in (1, 2):
            comentarista = perfiles[(i + desfase) % len(perfiles)]
            comentario, _ = m.Comentario.objects.get_or_create(
                publicacion=publicacion, usuario=comentarista,
                texto=("Demo · Buena idea para probar este mes." if desfase == 1 else "Demo · Gracias por compartir."),
            )
            m.Reaccion.objects.get_or_create(publicacion=publicacion, usuario=comentarista, defaults={"tipo": "ME_GUSTA"})
        if i in (1, 4, 7):
            m.ReporteComunidad.objects.get_or_create(
                comentario=comentario, usuario=cuenta, motivo="Demo · Revisar el contexto de este comentario.",
            )

    crear_actividad(perfiles, socios, cursos, beneficios, campanas, admin, ahora)
    crear_resultados_operativos(obtener, perfiles, socios, campanas, admin, ahora)
    crear_catalogo_adicional(obtener, hoy, fin)


def crear_catalogo_adicional(obtener, hoy, fin):
    """Amplía variedad de juegos (EMPAREJAR), niveles, insignias y convenios de salud/bienestar."""
    for umbral, nombre in ((200, "Demo · Bronce"), (400, "Demo · Plata"), (700, "Demo · Oro"), (1000, "Demo · Platino")):
        m.Nivel.objects.get_or_create(umbral_puntos=umbral, defaults={"nombre": nombre})

    for nombre, criterio, umbral in (
        ("Embajador Cooperativo", "CONVERSION", 1),
        ("Jugador Destacado", "JUEGO", 1),
        ("Asistente de Talleres", "TALLER", 1),
        ("Cumplidor de Retos", "RETO", 1),
    ):
        obtener(m.Insignia, "nombre", nombre, criterio=criterio, umbral=umbral)

    preguntas_emparejar = [
        {"enunciado": "Empareja: Fondo de emergencia", "opciones": ["Ahorro para imprevistos", "Gasto impulsivo"], "correcta": 0},
        {"enunciado": "Empareja: Tasa preferencial", "opciones": ["Beneficio para socios", "Multa bancaria"], "correcta": 0},
    ]
    for nombre_j, instr in (
        ("Empareja conceptos de ahorro", "Relaciona cada concepto financiero con su definición correcta."),
        ("Empareja productos cooperativos", "Identifica el beneficio correspondiente a cada servicio de la cooperativa."),
    ):
        obtener(m.Juego, "nombre", nombre_j, tipo="EMPAREJAR", estado="ACTIVO", max_intentos=3,
                instrucciones=instr, preguntas=preguntas_emparejar)

    for entidad, desc, ben, costo in (
        ("Seguro de Salud Familiar COAC",
         "Convenio de bienestar familiar: consultas médicas, subsidios y cobertura para cónyuge y hasta tres hijos (sin datos clínicos).",
         "Cobertura médica familiar preferencial", 120),
        ("Centro Odontológico Aliado",
         "Descuento institucional en limpiezas y chequeos preventivos para socios activos.",
         "25 % de descuento en prevención dental", 80),
    ):
        conv = obtener(m.Convenio, "entidad", entidad, tipo="SALUD", vigencia=fin,
                       descripcion=desc, condiciones="Solo socios activos. Sin registro de datos clínicos.", beneficio=ben)
        obtener(m.Beneficio, "nombre", f"Beneficio {entidad}", convenio=conv, costo_puntos=costo, stock=15,
                descripcion=desc, condiciones="Sujeto a vigencia del convenio.", desde=hoy, hasta=fin, activo=True)


def crear_resultados_operativos(obtener, perfiles, socios, campanas, admin, ahora):
    sorteo = obtener(
        m.Sorteo, "nombre", "Gala cooperativa con resultados", campana=campanas[3],
        premio="Kit de planificación familiar", condiciones="Ejemplo con dos ganadores y un suplente.",
        origen="CONVERSION", fecha=ahora - timedelta(days=3), estado="ACTIVO", num_ganadores=2, num_suplentes=1,
    )
    if sorteo.estado == "ACTIVO":
        conversiones = m.Conversion.objects.filter(referido__codigo__socio__in=socios,
                                                   referido__prospecto__correo__endswith="@escenarios.pjl.example.test")
        for conversion in conversiones.select_related("referido__codigo"):
            m.ParticipacionSorteo.objects.get_or_create(
                sorteo=sorteo, origen_tipo="CONVERSION", origen_id=conversion.pk,
                defaults={"socio": conversion.referido.codigo.socio},
            )
        n.ejecutar_sorteo(admin, sorteo.pk)

    for indice, (estado, decision, detalle) in enumerate((
        ("VISIBLE", "DESCARTAR", "El mensaje es respetuoso y se conserva."),
        ("OCULTA", "OCULTAR", "El mensaje se oculta para revisión."),
        ("ELIMINADA", "ELIMINAR", "El mensaje se retira de la comunidad."),
    )):
        publicacion, _ = m.Publicacion.objects.get_or_create(
            usuario=perfiles[indice], texto=f"Demo · Ejemplo de moderación: {decision.lower()}.",
            defaults={"estado_moderacion": estado},
        )
        reporte, nuevo = m.ReporteComunidad.objects.get_or_create(
            publicacion=publicacion, usuario=perfiles[indice + 1],
            motivo="Demo · Caso de moderación con resolución registrada.",
            defaults={"resuelto_en": ahora, "resolucion": detalle},
        )
        if nuevo:
            n.auditar(admin, reporte, "MODERAR_COMUNIDAD", decision=decision, motivo=detalle)

    for indice, campana in enumerate(campanas[:4]):
        for semana, canal in enumerate(("Diseño de piezas", "Promoción en agencia", "Difusión digital"), start=1):
            m.GastoCampana.objects.get_or_create(
                campana=campana, concepto=f"Demo · {canal}",
                defaults={"fecha": ahora.date() - timedelta(days=7 * semana),
                          "importe": Decimal(15 * (indice + semana + 1))},
            )


def crear_actividad(perfiles, socios, cursos, beneficios, campanas, admin, ahora):
    estados = ("REGISTRADO", "CONFIRMADO", "EN_SEGUIMIENTO", "CONVERTIDO", "RECHAZADO", "EXPIRADO")
    plantilla, _ = m.PlantillaNotificacion.objects.get_or_create(
        evento="DEMO_ESCENARIOS", canal="INTERNA", defaults={"titulo": "Demo · Actividad", "cuerpo": "{mensaje}"},
    )
    for i, (cuenta, socio) in enumerate(zip(perfiles, socios)):
        codigo = m.CodigoReferido.generar_para(socio)
        for j, estado in enumerate(estados):
            correo = f"prospecto-{i + 1}-{j + 1}@escenarios.pjl.example.test"
            confirmado = estado in ("CONFIRMADO", "EN_SEGUIMIENTO", "CONVERTIDO", "RECHAZADO")
            prospecto, _ = m.Prospecto.objects.get_or_create(correo=correo, defaults={
                "contacto": correo, "nombre": f"Prospecto demo {i + 1}-{j + 1}", "producto": ("Ahorro", "Crédito", "Tarjeta")[j % 3],
                "estado": "CONFIRMADO" if confirmado else ("EXPIRADO" if estado == "EXPIRADO" else "REGISTRADO"),
                "consentimiento_en": ahora - timedelta(days=j + 1),
                "confirmado_en": ahora - timedelta(days=j) if confirmado else None,
                "expira_en": ahora + timedelta(days=-1 if estado == "EXPIRADO" else 2),
            })
            referido, _ = m.Referido.objects.get_or_create(prospecto=prospecto, defaults={
                "codigo": codigo, "campana": campanas[j % 4], "estado": estado,
            })
            if estado == "CONVERTIDO" and referido.estado == estado:
                conversion, nueva = m.Conversion.objects.get_or_create(referido=referido, defaults={
                    "tipo_evento": "APERTURA_CUENTA", "monto_captado": Decimal(150 + 75 * i), "validado_por": admin,
                })
                if nueva:
                    n.acreditar(socio, "CONVERSION", conversion.pk)

        for j, curso in enumerate(cursos[:3]):
            inscripcion, nueva = m.Inscripcion.objects.get_or_create(socio=socio, capacitacion=curso)
            if not nueva:
                continue
            escenario = (i + j) % 4
            unidades = m.ModuloCapacitacion.objects.filter(capacitacion=curso).order_by("orden")
            for unidad in unidades[:(0, 1, 3, 3)[escenario]]:
                m.Progreso.objects.create(inscripcion=inscripcion, unidad=unidad, porcentaje=100)
            if escenario >= 2:
                n.evaluar(cuenta, curso.pk, [0, 0] if escenario == 3 else [1, 1])

        if i != 5:
            m.MovimientoPuntos.objects.get_or_create(
                socio=socio, tipo="ACREDITACION", origen_tipo="AJUSTE", origen_id=-socio.pk,
                defaults={"cantidad": 500 + 60 * i, "motivo": "Demo · Saldo inicial sintético"},
            )
        for j, estado in enumerate(("PENDIENTE", "APROBADA", "ENTREGADA", "RECHAZADA")):
            if i == 5:
                break
            clave = uuid5(NAMESPACE_URL, f"pjl-demo/canje/{cuenta.username}/{j}")
            if m.Canje.objects.filter(socio=socio, clave=clave).exists():
                continue
            canje = n.solicitar_canje(cuenta, beneficios[j].pk, clave)
            if estado == "PENDIENTE":
                continue
            n.resolver_canje(admin, canje.pk, "APROBADA" if estado == "ENTREGADA" else estado, "Demo · Historial de canje")
            if estado == "ENTREGADA":
                n.resolver_canje(admin, canje.pk, estado, "Demo · Entrega registrada")
        for j, titulo in enumerate(("Referencia en seguimiento", "Conversión confirmada", "Actividad de la semana")):
            m.Notificacion.objects.get_or_create(
                destinatario=cuenta, clave_evento=f"demo:escenarios:{cuenta.username}:{j}", defaults={
                    "plantilla": plantilla, "evento": "DEMO_ESCENARIOS", "titulo": f"Demo · {titulo}",
                    "mensaje": "Mensaje de ejemplo disponible en tu bandeja.", "estado": "ENVIADA",
                    "enviada_en": ahora, "leida_en": ahora if j == 0 else None,
                },
            )
