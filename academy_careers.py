"""Astro Academy, topic 8: Space careers (/academy/<slug>/, Spanish from es_site.py). Four lessons of 4 or 5 short steps, a three question quiz and a badge kept only in
this browser. Every requirement is NASA's or ESA's own, from the page named under Sources, and each step says "NASA says" so a rule that changes later is plain to
see; the pages were read on the day in academy_lessons.CHECKED (research and gaps: docs/ACADEMY.md, docs/research_careers.json). Requirements change: the
lessons say to check NASA's page before applying. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside its Spanish; the Spanish file is made
from ES (`python3 academy_careers.py --es`)."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


def src(en, es, url):
    ES[en] = es
    return (en, url)


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
BECOME = src("NASA: how to become an astronaut", "NASA: cómo ser astronauta", "https://www.nasa.gov/humans-in-space/astronauts/become-an-astronaut/")
OLDREQ = src("NASA: astronaut requirements (the January 2024 version)", "NASA: requisitos para astronautas (la versión de enero de 2024)", "https://www.nasa.gov/humans-in-space/astronauts/astronaut-requirements/")
CLASS25 = src("NASA: the 2025 class of astronaut candidates", "NASA: la clase de 2025 de candidatos a astronauta", "https://www.nasa.gov/news-release/nasa-selects-all-american-2025-class-of-astronaut-candidates/")
ESAPRE = src("ESA: the new generation of ESA astronauts", "ESA: la nueva generación de astronautas de la ESA", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/ESA_presents_new_generation_of_ESA_astronauts")
ESAGRAD = src("ESA: the astronaut class of 2022 graduates", "ESA: se gradúa la clase de astronautas de 2022", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/ESA_s_astronaut_class_of_2022_graduate")
ENG = src("NASA: engineering careers", "NASA: carreras de ingeniería", "https://www.nasa.gov/careers/engineering/")
FDFAQ = src("NASA: flight director application FAQ", "NASA: preguntas frecuentes sobre ser director de vuelo", "https://www.nasa.gov/flight-director-application-faq/")
EYE = src("NASA podcast: Mission Control, eye of the storm", "Pódcast de la NASA: Control de Misión, el ojo de la tormenta", "https://www.nasa.gov/podcasts/houston-we-have-a-podcast/mission-control-eye-of-the-storm/")
CORR = src("NASA podcast: Mission Control, the communications corridor", "Pódcast de la NASA: Control de Misión, el corredor de comunicaciones", "https://www.nasa.gov/podcasts/houston-we-have-a-podcast/mission-control-the-communications-corridor/")
PATHW = src("NASA: Pathways opportunities", "NASA: oportunidades de Pathways", "https://www.nasa.gov/careers/pathways/pathways-opportunities/")
INTERN = src("NASA: internship programs", "NASA: programas de pasantías", "https://www.nasa.gov/learning-resources/internship-programs/")

DIAGRAMS = {
    "career-astronaut": ('<g data-from="1"><circle cx="180" cy="110" r="36" ' + S + '/><path d="M130 220 C130 160 230 160 230 220 V300 H130Z" ' + S + '/></g>'
                         '<g data-from="3"><path d="M250 150 L300 150 M250 180 L300 180" ' + S + '/></g><g data-from="4"><circle cx="270" cy="250" r="22" ' + S + '/><path d="M270 238 V250 L280 256" ' + S + '/></g>'),
    "career-engineer": ('<g data-from="1"><rect x="90" y="180" width="60" height="100" rx="6" ' + S + '/></g><g data-from="2"><circle cx="220" cy="230" r="40" ' + S + '/><path d="M220 190 V170 M220 270 V290 M180 230 H160 M260 230 H280" ' + S + '/></g>'
                        '<g data-from="3"><path d="M120 150 L250 100" class="arc" ' + S + '/></g>'),
    "career-control": ('<g data-from="1"><rect x="60" y="120" width="240" height="140" rx="10" ' + S + '/></g><g data-from="2"><path d="M90 160 H150 M90 190 H190 M90 220 H130" ' + S + '/></g><g data-from="3"><circle cx="250" cy="190" r="26" ' + S + '/><path d="M250 190 V172" ' + S + '/></g>'),
    "career-start": ('<path d="M60 310 H320" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                     '<g data-from="1"><path d="M60 310 V260 H130 V310" ' + S + '/></g><g data-from="2"><path d="M130 260 V210 H200 V260" ' + S + '/></g><g data-from="3"><path d="M200 210 V160 H270 V210" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "career-astronaut", "title": x("Becoming an astronaut", "Ser astronauta"),
     "intro": x("The rules come from NASA's own pages. They change, so check the page before you plan around them.", "Las reglas vienen de las propias páginas de la NASA. Cambian, así que revisa la página antes de hacer planes."),
     "steps": (
         (x("The basics", "Lo básico"), x("NASA says an astronaut candidate must be a U.S. citizen, hold a master's degree in a STEM field from an accredited school, and pass the NASA long duration flight astronaut physical. STEM fields are engineering, biological or physical science, computer science and mathematics.", "La NASA dice que un candidato a astronauta debe ser ciudadano estadounidense, tener una maestría en un campo STEM de una institución acreditada y aprobar el examen físico de la NASA para astronautas de larga duración. Los campos STEM son ingeniería, ciencias biológicas o físicas, informática y matemáticas."), ()),
         (x("Experience", "Experiencia"), x("NASA's current page asks for at least three years of related professional experience after the degree. Pilots can instead log 750 hours as pilot in command in high performance jets. An older NASA page, from January 2024, said two years or 1,000 hours, so the rule has changed.", "La página actual de la NASA pide al menos tres años de experiencia profesional relacionada después del título. Los pilotos pueden en cambio acumular 750 horas como piloto al mando en aviones a reacción de alto rendimiento. Una página anterior de la NASA, de enero de 2024, decía dos años o 1.000 horas, así que la regla ha cambiado."), ()),
         (x("How people are chosen", "Cómo se elige a las personas"), x("An Astronaut Selection Board reviews applications and interviews a small group at Johnson Space Center in Houston. About half are invited back for second interviews, and new candidates are chosen from them.", "Una Junta de Selección de Astronautas revisa las solicitudes y entrevista a un grupo pequeño en el Centro Espacial Johnson de Houston. Cerca de la mitad vuelve para segundas entrevistas, y de ellos se eligen los nuevos candidatos."), ()),
         (x("Training", "Entrenamiento"), x("Chosen candidates spend about two years at Johnson Space Center learning basic astronaut skills such as spacewalking, space station operations, jet flying and robotic arm control.", "Los candidatos elegidos pasan unos dos años en el Centro Espacial Johnson aprendiendo habilidades básicas de astronauta, como caminatas espaciales, operaciones de la estación espacial, vuelo en jets y control del brazo robótico."), ()),
         (x("How many are chosen", "Cuántos se eligen"), x("NASA announced its 2025 class on September 22, 2025: 10 candidates from more than 8,000 applicants. ESA's 2022 call drew more than 22,500 applicants and chose five astronaut candidates and a reserve of 12.", "La NASA anunció su clase de 2025 el 22 de septiembre de 2025: 10 candidatos entre más de 8.000 solicitantes. La convocatoria de 2022 de la ESA tuvo más de 22.500 solicitantes y eligió a cinco candidatos a astronauta y una reserva de 12."), ()),
     ),
     "quiz": (
         (x("What degree does NASA ask of astronaut candidates?", "¿Qué título pide la NASA a los candidatos a astronauta?"), (x("A master's degree in a STEM field", "Una maestría en un campo STEM"), x("No degree, only a good fitness test", "Ningún título, solo una buena prueba física"), x("A degree in art, music or dance only", "Solo un título en arte, música o danza")), 0, x("NASA's page asks for a master's degree in a STEM field.", "La página de la NASA pide una maestría en un campo STEM.")),
         (x("About how long do candidates train at Johnson Space Center?", "¿Cuánto entrenan los candidatos en el Centro Espacial Johnson?"), (x("About two years", "Unos dos años"), x("About two days", "Unos dos días"), x("About twenty years", "Unos veinte años")), 0, x("Chosen candidates spend about two years learning basic astronaut skills.", "Los candidatos elegidos pasan unos dos años aprendiendo habilidades básicas.")),
         (x("Why check NASA's page before applying?", "¿Por qué revisar la página de la NASA antes de postular?"), (x("The rules change", "Las reglas cambian"), x("It is a secret", "Es un secreto"), x("It is in another language", "Está en otro idioma")), 0, x("The experience rule changed between January 2024 and now.", "La regla de experiencia cambió entre enero de 2024 y ahora.")),
     ),
     "sources": (BECOME, OLDREQ, CLASS25, ESAPRE, ESAGRAD), "also": ()},
    {"slug": "career-engineer", "title": x("Engineers", "Ingenieros"),
     "intro": x("Most people who build rockets and spacecraft are engineers. NASA says there are many kinds.", "La mayoría de las personas que construyen cohetes y naves son ingenieros. La NASA dice que hay muchos tipos."),
     "steps": (
         (x("Twenty kinds of engineer", "Veinte tipos de ingeniero"), x("NASA says it hires 20 types of engineers. The most common are aerospace, general and computer engineers.", "La NASA dice que contrata 20 tipos de ingenieros. Los más comunes son los aeroespaciales, los generales y los de computación."), ()),
         (x("What they build", "Qué construyen"), x("NASA engineers design powerful rockets for deep space, build instruments to look for water on Mars, and develop new propulsion and supersonic flight technology.", "Los ingenieros de la NASA diseñan cohetes potentes para el espacio profundo, construyen instrumentos para buscar agua en Marte y desarrollan nueva propulsión y tecnología de vuelo supersónico."), ()),
         (x("Hardware and software", "Hardware y software"), x("Aerospace engineers at NASA produce the hardware and software needed to test and run spacecraft flight systems.", "Los ingenieros aeroespaciales de la NASA producen el hardware y el software necesarios para probar y operar los sistemas de vuelo de las naves."), ()),
         (x("What NASA values", "Qué valora la NASA"), x("NASA says it values technical skill, thinking about whole systems, and teamwork. That page does not state a required degree. For the flight director job, NASA lists a bachelor's degree in engineering, a biological or physical science, computer science or mathematics as the minimum.", "La NASA dice que valora la habilidad técnica, pensar en sistemas completos y el trabajo en equipo. Esa página no indica un título obligatorio. Para el puesto de director de vuelo, la NASA indica como mínimo una licenciatura en ingeniería, ciencias biológicas o físicas, informática o matemáticas."), ()),
     ),
     "quiz": (
         (x("How many types of engineer does NASA say it hires?", "¿Cuántos tipos de ingeniero dice la NASA que contrata?"), (x("20", "20"), x("2", "2"), x("200", "200")), 0, x("NASA says it hires 20 types.", "La NASA dice que contrata 20 tipos.")),
         (x("What do aerospace engineers at NASA produce?", "¿Qué producen los ingenieros aeroespaciales de la NASA?"), (x("Hardware and software for spacecraft flight systems", "Hardware y software para sistemas de vuelo de naves"), x("Only paperwork and meeting schedules for managers", "Solo papeleo y horarios de reuniones para gerentes"), x("Only food and supplies for the crew's meals", "Solo comida y suministros para las comidas de la tripulación")), 0, x("They produce the hardware and software to test and run flight systems.", "Producen el hardware y el software para probar y operar sistemas de vuelo.")),
         (x("Does NASA's engineering page state a required degree?", "¿La página de ingeniería de la NASA indica un título obligatorio?"), (x("No, it does not", "No, no lo indica"), x("Yes, a doctorate", "Sí, un doctorado"), x("Yes, a pilot's licence", "Sí, una licencia de piloto")), 0, x("It names skills it values but no required degree.", "Nombra las habilidades que valora pero no un título obligatorio.")),
     ),
     "sources": (ENG, FDFAQ), "also": ()},
    {"slug": "career-control", "title": x("Flight controllers and Mission Control", "Controladores de vuelo y el Control de Misión"),
     "intro": x("Behind every crewed flight is a room of people watching every number. Here is what they do.", "Detrás de cada vuelo tripulado hay una sala de personas vigilando cada cifra. Esto es lo que hacen."),
     "steps": (
         (x("Around the clock", "Las 24 horas"), x("Flight controllers monitor and control the International Space Station around the clock from Mission Control in Houston.", "Los controladores de vuelo vigilan y controlan la Estación Espacial Internacional las 24 horas desde el Control de Misión en Houston."), ("iss",)),
         (x("The Flight Director and CAPCOM", "El Director de Vuelo y el CAPCOM"), x("The Flight Director leads the flight control team and makes real time risk decisions. CAPCOM is the crew's single point of contact and relays what other consoles need to say.", "El Director de Vuelo dirige al equipo de control y toma decisiones de riesgo en tiempo real. El CAPCOM es el único punto de contacto de la tripulación y transmite lo que otras consolas necesitan decir."), ()),
         (x("Other consoles", "Otras consolas"), x("Other consoles include GC, the link to the ground network, CRONUS, for onboard communications systems, RIO, the liaison with the Russian segment, and PAO, public affairs.", "Otras consolas son GC, el enlace con la red terrestre, CRONUS, para los sistemas de comunicaciones a bordo, RIO, el enlace con el segmento ruso, y PAO, asuntos públicos."), ()),
         (x("Who becomes one", "Quién llega a serlo"), x("Flight control roles generally require STEM degrees. Most Flight Directors were promoted from within the team, though NASA now also recruits people with military or commercial space experience. CAPCOMs were once all astronauts, and since the early 2000s NASA has also chosen engineer CAPCOMs.", "Los puestos de control de vuelo suelen requerir títulos STEM. La mayoría de los Directores de Vuelo fueron ascendidos desde el propio equipo, aunque ahora la NASA también recluta personas con experiencia militar o espacial comercial. Los CAPCOM antes eran todos astronautas, y desde principios de los años 2000 la NASA también elige ingenieros como CAPCOM."), ()),
         (x("Training to lead", "Entrenarse para dirigir"), x("Flight Director training takes about a year, including roughly seven months of classes, many simulations with multiple failures, and later time in the hot seat. Prior flight controller work is not required.", "El entrenamiento de Director de Vuelo dura cerca de un año, con unos siete meses de clases, muchas simulaciones con múltiples fallas y luego tiempo en el puesto. No se exige haber trabajado antes como controlador de vuelo."), ()),
     ),
     "quiz": (
         (x("Who is the crew's single point of contact?", "¿Quién es el único punto de contacto de la tripulación?"), (x("CAPCOM", "El CAPCOM"), x("The Flight Director", "El Director de Vuelo"), x("PAO", "PAO")), 0, x("CAPCOM relays what other consoles need to say to the crew.", "El CAPCOM transmite a la tripulación lo que otras consolas necesitan decir.")),
         (x("Who makes real time risk decisions?", "¿Quién toma las decisiones de riesgo en tiempo real?"), (x("The Flight Director on duty", "El director de vuelo de turno"), x("The press waiting outside", "La prensa que espera afuera"), x("The visitors in the gallery", "Los visitantes de la galería")), 0, x("The Flight Director leads the team and makes those decisions.", "El Director de Vuelo dirige al equipo y toma esas decisiones.")),
         (x("Are CAPCOMs always astronauts today?", "¿Los CAPCOM son siempre astronautas hoy?"), (x("No, engineers can serve too", "No, los ingenieros también pueden serlo"), x("Yes, always astronauts only", "Sí, siempre solo astronautas"), x("They are always test pilots", "Siempre son pilotos de pruebas")), 0, x("Since the early 2000s NASA has also chosen engineer CAPCOMs.", "Desde principios de los años 2000 la NASA también elige ingenieros como CAPCOM.")),
     ),
     "sources": (EYE, CORR, FDFAQ), "also": ()},
    {"slug": "career-start", "title": x("Technicians and how to start", "Técnicos y cómo empezar"),
     "intro": x("You can start before you graduate. These are the NASA programs for students, as NASA describes them.", "Puedes empezar antes de graduarte. Estos son los programas de la NASA para estudiantes, como la NASA los describe."),
     "steps": (
         (x("Engineering technicians", "Técnicos de ingeniería"), x("NASA lists Engineering Technician Pathways positions at Kennedy Space Center and Langley, starting January 25, 2027, with applications through USAJOBS. Preferred majors include aerospace, electrical, electronics, industrial, mechanical and manufacturing engineering technology, plus mechatronics and robotics.", "La NASA publica puestos de técnico de ingeniería de Pathways en el Centro Espacial Kennedy y en Langley, a partir del 25 de enero de 2027, con solicitudes a través de USAJOBS. Las carreras preferidas incluyen tecnología de ingeniería aeroespacial, eléctrica, electrónica, industrial, mecánica y de manufactura, además de mecatrónica y robótica."), ()),
         (x("Pathways internships", "Pasantías Pathways"), x("Pathways internships are paid federal internships where students rotate through assignments and can be converted to full time civil service roles after finishing the program.", "Las pasantías Pathways son pasantías federales pagadas donde los estudiantes rotan por distintas tareas y pueden pasar a puestos de servicio civil de tiempo completo al terminar el programa."), ()),
         (x("Pathways requirements", "Requisitos de Pathways"), x("Pathways asks for U.S. citizenship, age 16 or older, at least half time enrollment, at least 15 semester hours done, and a 2.9 grade point average.", "Pathways pide ciudadanía estadounidense, 16 años o más, matrícula de al menos medio tiempo, al menos 15 horas semestrales cursadas y un promedio de 2,9."), ()),
         (x("Short internships", "Pasantías cortas"), x("OSTEM internships are paid, short term and offered in summer, fall and spring. High school seniors can apply for summer. They need U.S. citizenship, age 18 and a 3.0 grade point average.", "Las pasantías OSTEM son pagadas, de corta duración y se ofrecen en verano, otoño y primavera. Los estudiantes del último año de secundaria pueden postular al verano. Piden ciudadanía estadounidense, 18 años y un promedio de 3,0."), ()),
     ),
     "quiz": (
         (x("Are NASA Pathways internships paid?", "¿Son pagadas las pasantías Pathways de la NASA?"), (x("Yes", "Sí"), x("No", "No"), x("Only in summer", "Solo en verano")), 0, x("NASA describes them as paid federal internships.", "La NASA las describe como pasantías federales pagadas.")),
         (x("Where do you apply for the Kennedy technician positions?", "¿Dónde se postula a los puestos de técnico del Kennedy?"), (x("USAJOBS", "USAJOBS"), x("A launch pad", "Una plataforma de lanzamiento"), x("A telescope", "Un telescopio")), 0, x("NASA says applications go through USAJOBS.", "La NASA dice que las solicitudes se hacen a través de USAJOBS.")),
         (x("Can a high school senior apply to an OSTEM internship?", "¿Puede postular a una pasantía OSTEM un estudiante de último año de secundaria?"), (x("Yes, for summer", "Sí, para el verano"), x("No, never", "No, nunca"), x("Only after a doctorate", "Solo después de un doctorado")), 0, x("NASA says high school seniors can apply for summer.", "La NASA dice que los estudiantes del último año de secundaria pueden postular al verano.")),
     ),
     "sources": (PATHW, INTERN), "also": ()},
)

ES["Astronauts, engineers, flight controllers and how a student can start, in NASA's and ESA's own words."] = "Astronautas, ingenieros, controladores de vuelo y cómo puede empezar un estudiante, con las palabras de la NASA y la ESA."
UI_ES = {"Space careers": "Carreras espaciales"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Space careers lessons (academy_careers.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-careers.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
