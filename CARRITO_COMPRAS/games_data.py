#!/usr/bin/env python3
"""
GameVault - Backend de datos de videojuegos
Lógica central en Python: catálogo, carrito, filtros, totales
"""

import json
from dataclasses import dataclass, field, asdict
from typing import Optional

# ─── MODELOS ───────────────────────────────────────────────────────────────────

@dataclass
class Game:
    id: int
    nombre: str
    precio: float
    categoria: str
    desarrollador: str
    año: int
    rating: float          # 0-10
    descripcion: str
    tags: list[str]
    plataformas: list[str]
    imagen_color: str      # color de acento para el card

@dataclass
class CartItem:
    game_id: int
    nombre: str
    precio: float
    cantidad: int = 1

    @property
    def subtotal(self) -> float:
        return self.precio * self.cantidad

@dataclass
class Cart:
    items: list[CartItem] = field(default_factory=list)

    def agregar(self, game: Game) -> None:
        for item in self.items:
            if item.game_id == game.id:
                item.cantidad += 1
                return
        self.items.append(CartItem(game_id=game.id, nombre=game.nombre, precio=game.precio))

    def eliminar(self, game_id: int) -> None:
        self.items = [i for i in self.items if i.game_id != game_id]

    def decrementar(self, game_id: int) -> None:
        for item in self.items:
            if item.game_id == game_id:
                if item.cantidad > 1:
                    item.cantidad -= 1
                else:
                    self.eliminar(game_id)
                return

    @property
    def total(self) -> float:
        return round(sum(i.subtotal for i in self.items), 2)

    @property
    def cantidad_total(self) -> int:
        return sum(i.cantidad for i in self.items)

    def vaciar(self) -> None:
        self.items.clear()


# ─── CATÁLOGO COMPLETO ─────────────────────────────────────────────────────────

def build_catalog() -> list[Game]:
    games = [
        # TERROR
        Game(1, "Resident Evil 4 Remake", 59.99, "terror", "Capcom", 2023, 9.3,
             "El agente Leon S. Kennedy es enviado a rescatar a la hija del presidente en un pueblo europeo plagado de una secta religiosa y criaturas mutadas. Un remake perfecto que redefine el survival horror moderno.",
             ["Survival", "Horror", "Acción"], ["PC", "PS5", "Xbox"], "#8b0000"),
        Game(2, "Silent Hill 2 Remake", 69.99, "terror", "Bloober Team", 2024, 9.1,
             "James Sunderland viaja a Silent Hill tras recibir una carta de su esposa muerta. Una pesadilla psicológica envuelta en niebla donde los monstruos reflejan las culpas internas del protagonista.",
             ["Psicológico", "Horror", "Atmosférico"], ["PC", "PS5"], "#4a0a6b"),
        Game(3, "Amnesia: The Bunker", 29.99, "terror", "Frictional Games", 2023, 8.2,
             "Atrapado en un búnker de la Primera Guerra Mundial con un monstruo que acecha en la oscuridad. Sobrevive con recursos limitados, ingenio y el sonido de tus propios latidos.",
             ["Survival", "Horror", "Sigilo"], ["PC", "PS5", "Xbox"], "#1a1a0a"),
        Game(4, "Alan Wake 2", 59.99, "terror", "Remedy Entertainment", 2023, 9.4,
             "El escritor Alan Wake lleva 13 años atrapado en el Lugar Oscuro. Una odisea de terror narrativo donde realidad y ficción se fusionan en una experiencia única y aterradora.",
             ["Horror", "Narrativo", "Thriller"], ["PC", "PS5", "Xbox"], "#0a1a2a"),
        Game(5, "Outlast Trials", 39.99, "terror", "Red Barrels", 2024, 8.0,
             "En plena Guerra Fría, prisioneros son sometidos a experimentos de lavado de cerebro. Sobrevive solo o con amigos en una pesadilla de terror cooperativo absolutamente despiadado.",
             ["Horror", "Cooperativo", "Sigilo"], ["PC", "PS5", "Xbox"], "#2a0a0a"),
        Game(6, "Dead Space Remake", 59.99, "terror", "EA Motive", 2023, 9.0,
             "Isaac Clarke desembarca en la USG Ishimura para descubrir una masacre perpetrada por los Necromorphs. El espacio nunca fue tan aterrador. Desmémbralos o muere.",
             ["Sci-Fi Horror", "Acción", "Survival"], ["PC", "PS5", "Xbox"], "#0a2a1a"),
        Game(7, "The Callisto Protocol", 34.99, "terror", "Striking Distance", 2022, 7.5,
             "Jacob Lee despierta en la prisión de máxima seguridad de Callisto, la luna de Júpiter. Una pesadilla sci-fi visceral y brutal con un sistema de combate cuerpo a cuerpo devastador.",
             ["Sci-Fi Horror", "Acción", "Aventura"], ["PC", "PS5", "Xbox"], "#1a0a3a"),
        Game(8, "Layers of Fear", 24.99, "terror", "Bloober Team", 2023, 7.8,
             "Un pintor enloquecido obsesionado con su obra maestra. Una actriz que no puede escapar de su pasado. Dos historias entrelazadas en una mansión que vive y respira miedo.",
             ["Psicológico", "Horror", "Artístico"], ["PC", "PS5", "Xbox"], "#3a1a0a"),
        Game(9, "Signalis", 19.99, "terror", "rose-engine", 2022, 9.0,
             "LSTR-512 busca a su compañera perdida en una colonia minera olvidada. Un survival horror retro con una narrativa poética y perturbadora sobre el amor, la memoria y el ciclo eterno.",
             ["Retro", "Horror", "Narrativo"], ["PC", "PS5", "Xbox", "Switch"], "#0a1a3a"),
        Game(10, "Dread Templar", 14.99, "terror", "T19 Games", 2022, 8.1,
             "Un cazador de demonios descarga su venganza a ritmo de metal. FPS retro inspirado en los clásicos de los 90, con oleadas de monstruos, secretos ocultos y una banda sonora que destroza.",
             ["FPS", "Retro", "Horror"], ["PC"], "#2a0a1a"),

        # ACCIÓN
        Game(11, "God of War Ragnarök", 69.99, "accion", "Santa Monica Studio", 2022, 9.5,
             "Kratos y Atreus se enfrentan al apocalipsis nórdico. Un viaje épico por los nueve reinos donde padre e hijo deben confrontar sus destinos y la cólera de los dioses.",
             ["Acción", "Aventura", "Mitología"], ["PS5", "PC"], "#c0722a"),
        Game(12, "Devil May Cry 5", 29.99, "accion", "Capcom", 2019, 9.4,
             "Nero, Dante y V se unen para derrotar a Urizen, el Rey Demonio. El hack and slash más estilizado de la historia. Stylish!",
             ["Hack & Slash", "Estilo", "Rock"], ["PC", "PS5", "Xbox"], "#c00000"),
        Game(13, "Sekiro: Shadows Die Twice", 59.99, "accion", "FromSoftware", 2019, 9.4,
             "Shinobi de un solo brazo busca vengar a su señor en el Japón feudal. Domina el arte del deflect o sufre la muerte repetida. La maestría tiene su recompensa.",
             ["Samurai", "Difícil", "Acción"], ["PC", "PS5", "Xbox"], "#8a6a20"),
        Game(14, "Doom Eternal", 39.99, "accion", "id Software", 2020, 9.1,
             "El Doom Slayer regresa para destruir el ejército del infierno. El FPS más frenético y visceral que existe. Mata, saquea, no te detengas. La velocidad es supervivencia.",
             ["FPS", "Metal", "Brutal"], ["PC", "PS5", "Xbox"], "#b02000"),
        Game(15, "Cyberpunk 2077: Phantom Liberty", 49.99, "accion", "CD Projekt Red", 2023, 9.2,
             "V se convierte en agente encubierto en Dogtown para rescatar a la presidenta de la NUSA. La expansión que redimió a Cyberpunk con una historia de espionaje deslumbrante.",
             ["Cyberpunk", "RPG", "Mundo Abierto"], ["PC", "PS5", "Xbox"], "#f7e305"),
        Game(16, "Batman: Arkham Knight", 19.99, "accion", "Rocksteady Studios", 2015, 9.0,
             "Batman enfrenta su mayor amenaza: el Caballero de Arkham y un Gotham tomada por los supervillanos. El finale épico de la trilogía incluye el Batimóvil en su máximo esplendor.",
             ["Superhéroe", "Mundo Abierto", "Sigilo"], ["PC", "PS5", "Xbox"], "#1a1a2a"),
        Game(17, "Ghostrunner 2", 34.99, "accion", "One More Level", 2023, 8.7,
             "Jack regresa como Ghostrunner con nuevas habilidades en un mundo cyberpunk post-apocalíptico. Mata en un golpe, muere en uno. La velocidad y la precisión son tu única religión.",
             ["Cyberpunk", "Plataformas", "Hardcore"], ["PC", "PS5", "Xbox"], "#00e5ff"),
        Game(18, "Metal Gear Solid V", 29.99, "accion", "Konami", 2015, 9.1,
             "Big Boss construye una nación de soldados sin patria mientras busca venganza. El pináculo del sigilo y la libertad táctica. Cada misión tiene mil soluciones posibles.",
             ["Sigilo", "Mundo Abierto", "Táctica"], ["PC", "PS5", "Xbox"], "#4a6a20"),
        Game(19, "Bayonetta 3", 59.99, "accion", "PlatinumGames", 2022, 8.5,
             "La bruja más poderosa del universo se enfrenta a criaturas de dimensiones alternativas. Combate salvaje, fanservice descarado y una narrativa multiversal completamente delirante.",
             ["Hack & Slash", "Estilo", "Fantasía"], ["Switch"], "#9a0a9a"),
        Game(20, "Returnal", 59.99, "accion", "Housemarque", 2021, 8.8,
             "Selene aterrizó en Átropos y no puede escapar del ciclo de muerte y resurrección. Un roguelite de ciencia ficción con combates febriles y una narrativa kafkiana absorbente.",
             ["Roguelite", "Sci-Fi", "Difícil"], ["PC", "PS5"], "#00c5b5"),

        # AVENTURA
        Game(21, "The Legend of Zelda: TotK", 69.99, "aventura", "Nintendo", 2023, 9.5,
             "Link explora los cielos, la superficie y las profundidades de Hyrule. La creatividad del juego es virtualmente ilimitada: construye máquinas, fusiona objetos, derrota a Ganon.",
             ["Mundo Abierto", "Sandbox", "Fantasía"], ["Switch"], "#3a7a2a"),
        Game(22, "Red Dead Redemption 2", 39.99, "aventura", "Rockstar Games", 2018, 9.7,
             "Arthur Morgan y la banda Van der Linde huyen de una América que los condena. La obra maestra del mundo abierto. Una elegía al salvaje oeste con una narrativa desgarradora.",
             ["Mundo Abierto", "Western", "Drama"], ["PC", "PS5", "Xbox"], "#8a4a10"),
        Game(23, "Elden Ring", 59.99, "aventura", "FromSoftware", 2022, 9.5,
             "El Empyrean sin Gracia deambula por las Tierras Intermedias buscando los fragmentos del Anillo Áureo. El RPG de acción definitivo: enorme, brutal y repleto de secretos.",
             ["RPG", "Mundo Abierto", "Soulslike"], ["PC", "PS5", "Xbox"], "#c0a030"),
        Game(24, "Horizon Forbidden West", 59.99, "aventura", "Guerrilla Games", 2022, 9.0,
             "Aloy viaja al oeste para detener una plaga que amenaza con exterminar toda vida. Un mundo postapocalíptico habitado por máquinas que es una maravilla visual y narrativa.",
             ["Mundo Abierto", "Sci-Fi", "Acción"], ["PS5", "PC"], "#c07a00"),
        Game(25, "Ghost of Tsushima", 49.99, "aventura", "Sucker Punch", 2020, 9.3,
             "Jin Sakai lucha por liberarse de sus principios de samurai para salvar su isla. Un poema visual ambientado en el Japón feudal con duelos épicos y naturaleza sublime.",
             ["Samurai", "Mundo Abierto", "Acción"], ["PS5", "PC"], "#c05020"),
        Game(26, "Death Stranding 2", 69.99, "aventura", "Kojima Productions", 2025, 9.2,
             "Sam regresa para conectar a una humanidad fragmentada a través de un mundo inhóspito. El segundo acto de la odisea de Hideo Kojima es aún más ambicioso y perturbador.",
             ["Indie", "Narrativo", "Experimental"], ["PS5"], "#2a5a7a"),
        Game(27, "The Witcher 3: Wild Hunt", 39.99, "aventura", "CD Projekt Red", 2015, 9.8,
             "Geralt de Rivia busca a su hija adoptiva Ciri a través de un mundo en guerra. La mejor narrativa secundaria de los videojuegos. Cada decisión tiene consecuencias reales.",
             ["RPG", "Mundo Abierto", "Fantasía"], ["PC", "PS5", "Xbox", "Switch"], "#5a4a10"),
        Game(28, "Hogwarts Legacy", 59.99, "aventura", "Avalanche Software", 2023, 8.5,
             "Explora Hogwarts en el siglo XIX con un mago capaz de dominar magia antigua y prohibida. El simulador de ser un estudiante de mago que todos soñábamos desde niños.",
             ["Magia", "Mundo Abierto", "Harry Potter"], ["PC", "PS5", "Xbox"], "#3a0a7a"),
        Game(29, "Star Wars Jedi: Survivor", 49.99, "aventura", "Respawn Entertainment", 2023, 8.9,
             "Cal Kestis continúa su huida del Imperio mientras descubre las ruinas de una civilización perdida. Combate de sable preciso, mundos hermosos y una historia emocionante.",
             ["Soulslike", "Sci-Fi", "Star Wars"], ["PC", "PS5", "Xbox"], "#1a4a6a"),
        Game(30, "Immortals Fenyx Rising", 29.99, "aventura", "Ubisoft", 2020, 8.0,
             "Fenyx, un humano con poderes divinos, debe salvar a los dioses griegos de la maldición de Tifón. Una aventura mitológica colorida con humor irreverente y puzzles ingeniosos.",
             ["Mitología", "Mundo Abierto", "Humor"], ["PC", "PS5", "Xbox", "Switch"], "#d4a000"),

        # SIMULADOR
        Game(31, "Microsoft Flight Simulator 2024", 69.99, "simulador", "Asobo Studio", 2024, 9.2,
             "Vuela cualquier aeronave sobre una recreación fotorrealista de la Tierra entera. Desde ultraligeros hasta Airbus A380, con meteorología en tiempo real y aeropuertos de todo el mundo.",
             ["Piloto", "Realista", "Sandbox"], ["PC", "Xbox"], "#1a4a8a"),
        Game(32, "Cities: Skylines 2", 49.99, "simulador", "Colossal Order", 2023, 7.5,
             "Diseña, construye y gestiona la ciudad de tus sueños. Gestiona transporte, economía, zonas y el bienestar de tus ciudadanos en el simulador urbano más complejo jamás creado.",
             ["Ciudad", "Gestión", "Sandbox"], ["PC"], "#2a7a3a"),
        Game(33, "Stardew Valley", 14.99, "simulador", "ConcernedApe", 2016, 9.5,
             "Abandona tu vida en la corporación y hereda la granja de tu abuelo. Cultiva, cría animales, explora minas, enamórate y construye la vida simple que siempre quisiste.",
             ["Granja", "Relajante", "Indie"], ["PC", "PS5", "Xbox", "Switch"], "#4a8a20"),
        Game(34, "Planet Zoo", 34.99, "simulador", "Frontier Developments", 2019, 9.1,
             "Diseña el zoológico perfecto donde cada animal tiene necesidades físicas y psicológicas reales. La gestión de hábitats, empleados y visitantes nunca fue tan profunda.",
             ["Zoológico", "Gestión", "Animales"], ["PC"], "#3a7a4a"),
        Game(35, "Euro Truck Simulator 2", 19.99, "simulador", "SCS Software", 2012, 9.0,
             "Conduce por las autopistas de Europa entregando carga de ciudad en ciudad. El simulador de camiones más meditativo y relajante que existe. La soledad de la carretera tiene su encanto.",
             ["Camiones", "Europa", "Relajante"], ["PC"], "#c07a30"),
        Game(36, "Farming Simulator 25", 34.99, "simulador", "Giants Software", 2024, 7.8,
             "Gestiona una granja moderna con más de 400 máquinas agrícolas reales. Cultiva, cosecha, cría ganado y expande tu empresa agrícola en tres entornos completamente diferentes.",
             ["Granja", "Maquinaria", "Cooperativo"], ["PC", "PS5", "Xbox"], "#8a7a20"),
        Game(37, "Two Point Campus", 24.99, "simulador", "Two Point Studios", 2022, 8.5,
             "Construye y gestiona una universidad desde cero con cursos como la alquimia, la caballería y la gastronomía espacial. Humor británico y profundidad estratégica en partes iguales.",
             ["Universidad", "Gestión", "Humor"], ["PC", "PS5", "Xbox", "Switch"], "#4a8a7a"),
        Game(38, "Kerbal Space Program 2", 49.99, "simulador", "Intercept Games", 2023, 7.9,
             "Diseña cohetes, satélites y estaciones espaciales para llevar a los Kerbals al cosmos. La física es real, los fracasos son épicos y el conocimiento que adquieres es genuino.",
             ["Espacio", "Física", "Sandbox"], ["PC"], "#1a2a5a"),
        Game(39, "House Flipper 2", 24.99, "simulador", "Empyrean", 2023, 8.0,
             "Compra casas destrozadas, complétalas y véndelas con beneficio. El ASMR de arreglar, pintar, limpiar y decorar viviendas es sorprendentemente adictivo y satisfactorio.",
             ["Casa", "Decoración", "Relajante"], ["PC", "PS5", "Xbox"], "#c0a080"),
        Game(40, "Surgeon Simulator 2", 19.99, "simulador", "Bossa Studios", 2020, 7.5,
             "Opera a pacientes con controles intencionalmente torpes en escenarios completamente absurdos. Un sandbox cooperativo de cirugía caótica que roza el surrealismo más puro.",
             ["Médico", "Humor", "Cooperativo"], ["PC", "PS5", "Xbox"], "#c00a0a"),

        # CARRERAS
        Game(41, "Forza Horizon 5", 59.99, "carreras", "Playground Games", 2021, 9.5,
             "Explora el México más espectacular al volante de más de 500 coches con licencia. La experiencia de mundo abierto para fans de los coches más completa y bella jamás creada.",
             ["Mundo Abierto", "México", "Arcade"], ["PC", "Xbox"], "#e07000"),
        Game(42, "Gran Turismo 7", 69.99, "carreras", "Polyphony Digital", 2022, 8.8,
             "La biblia del automovilismo virtual. Más de 400 coches meticulosamente modelados, física de simulación y el Café GT como homenaje a la historia del automóvil.",
             ["Simulación", "Realismo", "Coches"], ["PS5"], "#c0c0c0"),
        Game(43, "F1 24", 59.99, "carreras", "EA Sports", 2024, 7.9,
             "Sé el piloto de Fórmula 1 que siempre quisiste ser. Temporada completa, modo carrera mejorado y la simulación más fiel del Gran Circo con todos los circuitos y equipos oficiales.",
             ["Fórmula 1", "Simulación", "Deportes"], ["PC", "PS5", "Xbox"], "#e00000"),
        Game(44, "Need for Speed Unbound", 49.99, "carreras", "Criterion Games", 2022, 8.2,
             "Corre ilegalmente por las calles de Lakeshore con un estilo urbano único mezcla de realismo y arte callejero. Las apuestas son altas y la policía no tiene piedad.",
             ["Calle", "Ilegal", "Estilo"], ["PC", "PS5", "Xbox"], "#f0e000"),
        Game(45, "Dirt Rally 2.0", 34.99, "carreras", "Codemasters", 2019, 9.1,
             "El simulador de rally más exigente y recompensante que existe. Cada curva de tierra, nieve o grava es un duelo contra el cronómetro y contra tus propios límites.",
             ["Rally", "Simulación", "Off-road"], ["PC", "PS5", "Xbox"], "#8a5a00"),
        Game(46, "Wreckfest", 19.99, "carreras", "Bugbear Entertainment", 2018, 8.9,
             "Carreras de demolición con la física de choque más satisfactoria jamás programada. Destroza, aplasta y sobrevive en pistas de barro mientras tu coche se deshace en mil pedazos.",
             ["Destrucción", "Físicas", "Arcade"], ["PC", "PS5", "Xbox"], "#c04000"),
        Game(47, "The Crew Motorfest", 49.99, "carreras", "Ubisoft Ivory Tower", 2023, 8.0,
             "Explora Hawái en coche, moto, barco y avión con eventos temáticos inspirados en la cultura del motor. Un festival permanente de velocidad con centenares de actividades.",
             ["Mundo Abierto", "Hawaii", "Festival"], ["PC", "PS5", "Xbox"], "#0a8ac0"),
        Game(48, "Assetto Corsa Competizione", 29.99, "carreras", "Kunos Simulazioni", 2019, 9.0,
             "El simulador oficial del GT World Challenge. Coches GT3 y GT4 con física de nivel profesional. Los pilotos reales de GT3 lo usan para entrenar. La diferencia se siente.",
             ["GT3", "Simulación Pro", "Circuitos"], ["PC", "PS5", "Xbox"], "#1a3a6a"),
        Game(49, "Riders Republic", 39.99, "carreras", "Ubisoft Annecy", 2021, 8.1,
             "Compite en bici, esquís, ala delta y traje de vuelo en un parque natural masivo con multijugador de hasta 64 jugadores simultáneos. El festival de deportes extremos definitivo.",
             ["Deportes Extremos", "Multijugador", "Naturaleza"], ["PC", "PS5", "Xbox"], "#2a9a3a"),
        Game(50, "MotoGP 24", 49.99, "carreras", "Milestone", 2024, 8.0,
             "La temporada completa de MotoGP con todos los pilotos, motos y circuitos. El modo carrera permite escalar desde Moto3 hasta la élite de los 1000cc en años de competición.",
             ["MotoGP", "Simulación", "Motos"], ["PC", "PS5", "Xbox"], "#e07a00"),

        # ROL
        Game(51, "Baldur's Gate 3", 59.99, "rol", "Larian Studios", 2023, 9.8,
             "Tu grupo de aventureros lleva gusanos mentales en el cerebro y debe salvar el mundo del Plano Material. El RPG más profundo, narrativo y lleno de consecuencias jamás creado.",
             ["D&D", "Táctica", "Cooperativo"], ["PC", "PS5"], "#2a5a3a"),
        Game(52, "Persona 5 Royal", 59.99, "rol", "Atlus", 2019, 9.5,
             "Ryuji Sakamoto y los Ladrones Fantasma roban los corazones corrompidos de adultos abusivos. Un JRPG con sistema de confidentes, estilo visual único y banda sonora que define una generación.",
             ["JRPG", "Estilo", "Social"], ["PC", "PS5", "Xbox", "Switch"], "#c00020"),
        Game(53, "Final Fantasy XVI", 59.99, "rol", "Square Enix", 2023, 8.8,
             "Clive Rosfield busca venganza en un mundo donde los Eikons son armas de destrucción masiva. Un Final Fantasy adulto, oscuro y épico con combates de acción absolutamente espectaculares.",
             ["JRPG", "Acción", "Fantasía"], ["PC", "PS5"], "#0a4a8a"),
        Game(54, "Pathfinder: Wrath of the Righteous", 34.99, "rol", "Owlcat Games", 2021, 9.0,
             "Un cruzado se convierte en comandante mitológico para sellar la Trampa de los Demonios. El cRPG más profundo de la última decade, con mitología, elecciones y consecuencias épicas.",
             ["cRPG", "Táctica", "D&D"], ["PC", "PS5", "Xbox"], "#6a2a0a"),
        Game(55, "Divinity: Original Sin 2", 39.99, "rol", "Larian Studios", 2017, 9.5,
             "Cuatro Fuentes buscan la Divinidad en un mundo que los considera abominaciones. El RPG táctico cooperativo que cambió el género para siempre. Cada objeto es una herramienta de combate.",
             ["Táctica", "Cooperativo", "Fantasía"], ["PC", "PS5", "Xbox", "Switch"], "#4a0a6a"),
        Game(56, "Dragon's Dogma 2", 59.99, "rol", "Capcom", 2024, 8.7,
             "El Arisen regresa en un mundo vibrante donde las decisiones tienen consecuencias permanentes. Combates épicos contra bestias colosales con un sistema de Peones único.",
             ["Acción", "Mundo Abierto", "Fantasía"], ["PC", "PS5", "Xbox"], "#c07a00"),
        Game(57, "Tyranny", 14.99, "rol", "Obsidian Entertainment", 2016, 8.5,
             "El mal ya ganó. Sirves al Overlord Kyros como Fatebinder, ejecutando su voluntad en un mundo conquistado. Un RPG donde cada elección define si eres ejecutor, traidor o nuevo dios.",
             ["cRPG", "Narrativo", "Moral"], ["PC"], "#7a1a0a"),
        Game(58, "Vampire: The Masquerade Bloodlines 2", 49.99, "rol", "The Chinese Room", 2024, 8.2,
             "Seattle, 2020. Eres un vampiro recién creado en plena guerra de clanes. Intrigas, poderes de la oscuridad y una ciudad que palpita como una bestia hambrienta.",
             ["Vampiro", "Narrativo", "Inmersivo"], ["PC", "PS5", "Xbox"], "#5a0a1a"),
        Game(59, "Pillars of Eternity 2", 24.99, "rol", "Obsidian Entertainment", 2018, 8.9,
             "El Vigilante navega un archipiélago tropical en busca de un dios desaparecido. Un cRPG de riqueza narrativa inabarcable con combate táctico y lore enciclopédico.",
             ["cRPG", "Naval", "Filosofía"], ["PC", "PS5", "Xbox", "Switch"], "#2a5a8a"),
        Game(60, "Solasta: Crown of the Magister", 24.99, "rol", "Tactical Adventures", 2021, 8.3,
             "Un grupo de héroes explora las ruinas de una civilización perdida en el mundo de Solasta. El cRPG que implementa D&D 5ª edición con más fidelidad que cualquier otro.",
             ["D&D", "Táctica", "Indie"], ["PC", "PS5", "Xbox"], "#3a4a7a"),

        # RPG
        Game(61, "Monster Hunter World: Iceborne", 39.99, "rpg", "Capcom", 2019, 9.5,
             "El Cazador se enfrenta a Velkhana y las bestias del nuevo mundo de Hoarfrost. La expansión más monumental de Monster Hunter con criaturas que requieren estrategia y preparación meticulosa.",
             ["Caza", "Cooperativo", "Acción"], ["PC", "PS5", "Xbox"], "#4a8a9a"),
        Game(62, "Dark Souls III", 39.99, "rpg", "FromSoftware", 2016, 9.3,
             "El Hueco sin nombre recorre las cenizas del Vinculo de Fuego para enfrentarse a los Señores de las Cenizas. El punto culminante de la trilogía Souls. Duro, hermoso y profundamente triste.",
             ["Soulslike", "Acción", "Oscuro"], ["PC", "PS5", "Xbox"], "#3a2a5a"),
        Game(63, "Cyberpunk 2077", 39.99, "rpg", "CD Projekt Red", 2020, 8.9,
             "V acepta un chip que convierte su mente en el hogar de Johnny Silverhand. Night City es la ciudad más densa y viva del videojuego. Vive rápido, muere joven.",
             ["Cyberpunk", "Mundo Abierto", "Narrativo"], ["PC", "PS5", "Xbox"], "#f7e305"),
        Game(64, "Diablo IV", 69.99, "rpg", "Blizzard Entertainment", 2023, 8.5,
             "Lilith regresa al mundo de Santuario. Cinco clases con cientos de habilidades, un mundo oscuro y gothic y temporadas con contenido nuevo permanente. El ARPG de referencia.",
             ["ARPG", "Oscuro", "Loot"], ["PC", "PS5", "Xbox"], "#8a0a0a"),
        Game(65, "The Elder Scrolls V: Skyrim Anniversary", 49.99, "rpg", "Bethesda", 2021, 9.0,
             "El Dovahkiin despierta con el poder de los dragones en las provincias heladas de Skyrim. Una década después, sigue siendo el RPG de mundo abierto que define el género.",
             ["Mundo Abierto", "Dragones", "Magia"], ["PC", "PS5", "Xbox", "Switch"], "#6a8a9a"),
        Game(66, "Path of Exile 2", 0.00, "rpg", "Grinding Gear Games", 2024, 9.2,
             "La oscuridad regresó a Wraeclast en una secuela que redefine el ARPG. Seis nuevas clases, un sistema de habilidades revolucionario y la profundidad de build más brutal de la industria. Free to Play.",
             ["ARPG", "F2P", "Hardcore"], ["PC", "PS5", "Xbox"], "#7a4a00"),
        Game(67, "Nioh 2", 29.99, "rpg", "Team Ninja", 2020, 9.0,
             "Un medio-Yokai samurai caza espíritus en el Japón del Sengoku. El soulslike más profundo en cuanto a sistemas de combate. Aprende a dominar el Ki Pulse o sufre por siempre.",
             ["Soulslike", "Samurai", "Yokai"], ["PC", "PS5"], "#8a4a2a"),
        Game(68, "Remnant II", 39.99, "rpg", "Gunfire Games", 2023, 8.7,
             "Un superviviente viaja a mundos generados proceduralmente para luchar contra la Raíz. El soulslike de disparos más sorprendente del año con jefes diseñados para desafiar la mente.",
             ["Soulslike", "Disparos", "Cooperativo"], ["PC", "PS5", "Xbox"], "#2a5a4a"),
        Game(69, "Greedfall 2", 34.99, "rpg", "Spiders", 2024, 7.8,
             "Una nueva expedicionaria llega a Teer Fradee buscando la cura de la Malichor. Un RPG con diplomacia, romance y un sistema de facciones donde las palabras evitan tantas batallas como la espada.",
             ["Diplomacia", "Facciones", "Acción"], ["PC", "PS5", "Xbox"], "#5a7a3a"),
        Game(70, "Outward", 24.99, "rpg", "Nine Dots Studio", 2019, 8.0,
             "No eres el elegido. Eres un viajero normal que debe sobrevivir en un mundo hostil con hambre, sueño, enfermedades y deudas. El RPG de supervivencia más brutal y auténtico del mercado.",
             ["Supervivencia", "Cooperativo", "Indie"], ["PC", "PS5", "Xbox"], "#7a6a20"),
    ]
    return games


# ─── FUNCIONES DE LÓGICA ───────────────────────────────────────────────────────

def get_games_by_category(catalog: list[Game], category: str) -> list[Game]:
    return [g for g in catalog if g.categoria == category]

def get_game_by_id(catalog: list[Game], game_id: int) -> Optional[Game]:
    return next((g for g in catalog if g.id == game_id), None)

def search_games(catalog: list[Game], query: str) -> list[Game]:
    q = query.lower()
    return [g for g in catalog if q in g.nombre.lower() or q in g.descripcion.lower()
            or any(q in t.lower() for t in g.tags)]

def get_catalog_stats(catalog: list[Game]) -> dict:
    cats = {}
    for g in catalog:
        cats[g.categoria] = cats.get(g.categoria, 0) + 1
    return {
        "total": len(catalog),
        "por_categoria": cats,
        "precio_promedio": round(sum(g.precio for g in catalog) / len(catalog), 2),
        "precio_min": min(g.precio for g in catalog),
        "precio_max": max(g.precio for g in catalog),
    }

def apply_discount(cart: Cart, pct: float) -> float:
    """Devuelve el total con descuento aplicado."""
    return round(cart.total * (1 - pct / 100), 2)

def serialize_catalog(catalog: list[Game]) -> str:
    return json.dumps([asdict(g) for g in catalog], ensure_ascii=False, indent=2)

def serialize_cart(cart: Cart) -> str:
    return json.dumps({
        "items": [asdict(i) for i in cart.items],
        "total": cart.total,
        "cantidad_total": cart.cantidad_total
    }, ensure_ascii=False)


# ─── PUNTO DE ENTRADA: genera JSON para el frontend ───────────────────────────

if __name__ == "__main__":
    catalog = build_catalog()
    stats = get_catalog_stats(catalog)
    
    output = {
        "catalog": [asdict(g) for g in catalog],
        "stats": stats,
        "categories": {
            "terror":    {"label": "Terror",      "icon": "💀", "color": "#8b0000"},
            "accion":    {"label": "Acción",      "icon": "⚔️",  "color": "#c00000"},
            "aventura":  {"label": "Aventura",    "icon": "🗺️",  "color": "#c07a00"},
            "simulador": {"label": "Simulador",   "icon": "🎮",  "color": "#1a4a8a"},
            "carreras":  {"label": "Carreras",    "icon": "🏎️",  "color": "#e07000"},
            "rol":       {"label": "Rol",         "icon": "🧙",  "color": "#2a5a3a"},
            "rpg":       {"label": "RPG",         "icon": "🐉",  "color": "#6a0a0a"},
        }
    }
    
    with open("games_catalog.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Catálogo generado: {stats['total']} juegos en {len(stats['por_categoria'])} categorías")
    print(f"   Precio promedio: ${stats['precio_promedio']}")
    print(f"   Precio min/max: ${stats['precio_min']} / ${stats['precio_max']}")
