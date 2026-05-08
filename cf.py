import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import datetime, os, subprocess, sys, json, math, re
from PIL import Image, ImageTk

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm, mm
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable, PageBreak)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

# ════════════════════════════════════════
# PALETTE & TYPOGRAPHIE
# ════════════════════════════════════════
C_DARK      = "#0d1f17"
C_FOREST    = "#1a3a2a"
C_FOREST_M  = "#245038"
C_FOREST_L  = "#2f6847"
C_SAGE      = "#4a8c5c"
C_MINT      = "#7ab893"
C_CREAM     = "#f5f0e8"
C_CREAM_DOC = "#faf7f0"
C_GOLD      = "#c9a84c"
C_GOLD_L    = "#e8c96a"
C_TEXT      = "#f0ebe0"
C_MUTED     = "#a8c4b0"
C_RED       = "#f87171"
C_BORDER    = "#2f6847"
C_WHITE     = "#ffffff"

FONT_TITLE  = ("Georgia", 22, "bold")
FONT_SUB    = ("Georgia", 14, "bold")
FONT_BODY   = ("Helvetica", 11)
FONT_SMALL  = ("Helvetica", 9)
FONT_BOLD   = ("Helvetica", 11, "bold")
FONT_LABEL  = ("Helvetica", 10, "bold")
FONT_BIG    = ("Georgia", 28, "bold")
FONT_HERO   = ("Georgia", 36, "bold")

# ════════════════════════════════════════
# VALIDATION EMAIL ACADÉMIQUE (domaine uca.ac.ma)
# ════════════════════════════════════════
ACADEMIC_DOMAIN = "uca.ac.ma"

def is_valid_email_format(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))

def is_academic_account(email: str) -> bool:
    """Vérifie que l'email est un compte académique @uca.ac.ma."""
    if not is_valid_email_format(email):
        return False
    domain = email.split("@")[1].lower()
    return domain == ACADEMIC_DOMAIN

# ════════════════════════════════════════
# CRÉNEAUX
# ════════════════════════════════════════
CRENEAUX        = ["Lun 09:00","Lun 11:00","Lun 14:00","Mar 09:00","Mar 14:00","Mer 10:00","Jeu 09:00","Jeu 15:00","Ven 10:00"]
SPECIALITES     = ["🏺 Poterie","🪡 Tissage / Tapis","🪙 Bijouterie","🪵 Bois sculpté","🎨 Maroquinerie","🪔 Zellige"]
VILLES          = ["Marrakech","Fès","Rabat","Agadir","Ouarzazate","Tiznit","Essaouira","Casablanca"]
SPAM_WORDS      = ["spam","insulte","arnaque","escroquerie","merde","idiot","imbecile","cretin"]

EMOJI_MAP = {"poterie":"🏺","tissage":"🪡","bijoux":"🪙","bois":"🪵","maroquinerie":"🎨","zellige":"🪔"}
COLOR_MAP = {
    "poterie":      ("#8B4513","#D2691E"),
    "tissage":      ("#722F37","#C84B31"),
    "bijoux":       ("#1a3a5c","#2e6da4"),
    "bois":         ("#3B2314","#7B5E3B"),
    "maroquinerie": ("#3B1F0A","#8B4513"),
    "zellige":      ("#0d4f3c","#1a8a6e"),
}

# ════════════════════════════════════════
# GUIDE — CONTENU VOLUMINEUX (4 pages par artisanat)
# ════════════════════════════════════════
GUIDE_DEFAULT = {
    "poterie": {
        "emoji": "🏺", "nom": "La Poterie Marocaine",
        "couleur": "#8B4513", "couleur2": "#D2691E", "couleur3": "#FFDAB9",
        "histoire": (
            "La poterie marocaine est l'une des formes d'artisanat les plus anciennes du Maroc, "
            "avec des traces archéologiques remontant à plus de 5 000 ans, dès le Néolithique. "
            "Dans les sites préhistoriques de la région d'Ifrane et du Kef-el-Ghar, les fouilles "
            "ont mis au jour des fragments de céramique à décor incisé témoignant d'une maîtrise "
            "précoce de l'argile. Avec l'arrivée des Phéniciens au IXe siècle av. J.-C., puis "
            "des Romains qui fondèrent Volubilis, les techniques se diversifient — le tour rapide "
            "fait son apparition, bouleversant la production artisanale. Durant la période islamique, "
            "Fès s'impose comme capitale de la céramique émaillée. Sous les Idrissides (IXe siècle), "
            "des ateliers spécialisés se multiplient dans le quartier d'Ain Khail, produisant des "
            "pièces polychromes destinées à l'architecture des mosquées et des palais. "
            "Sous les Mérinides (XIIIe–XVe siècle), la ville compte plusieurs quartiers "
            "spécialisés où des centaines de potiers travaillent jour et nuit, donnant naissance "
            "à la célèbre faïence bleue au cobalt importé d'Iran. La technique du lustre métallique, "
            "héritée de Baghdad, enrichit encore la palette décorative. "
            "Dans le Rif et le Haut Atlas, c'est essentiellement les femmes berbères qui perpétuent "
            "cet art sacré, façonnant l'argile à la main, sans tour, selon des gestes transmis "
            "depuis des millénaires. Chaque pièce porte l'empreinte d'une culture, d'une mémoire "
            "et d'une identité amazighe vivante. Les motifs géométriques — losanges, zigzags, "
            "triangles — ne sont pas de simples ornements : ils constituent un langage symbolique "
            "codé, héritage d'une cosmologie préislamique profondément ancrée dans la terre et le ciel."
        ),
        "histoire_suite": (
            "Au XVIe siècle, l'expulsion des Morisques d'Espagne amène au Maroc des milliers "
            "d'artisans andalous porteurs de nouvelles techniques : l'émail stannifère blanc, "
            "les décors floraux raffinés, les formes élancées inspirées de la majolique italienne. "
            "Safi devient alors la capitale de la polychromie, rivalisant avec les ateliers de Séville. "
            "Au XIXe siècle, la poterie marocaine entre en contact avec les marchés européens grâce "
            "aux comptoirs de Tanger et d'Essaouira. Les collectionneurs français et anglais "
            "s'arrachent les pièces les plus fines de Fès, propulsant la production locale vers "
            "de nouveaux sommets de virtuosité. Aujourd'hui, la poterie marocaine vit une renaissance "
            "remarquable : les jeunes potiers s'approprient l'héritage ancestral tout en l'enrichissant "
            "d'influences contemporaines — formes épurées, cuissons alternatives (raku, fumage), "
            "collaboration avec des designers internationaux. Les coopératives de femmes du Haut Atlas "
            "exportent leurs créations dans les galeries de Paris, New York et Tokyo."
        ),
        "techniques": (
            "La richesse de la poterie marocaine tient à la diversité et à la qualité des argiles "
            "exploitées sur l'ensemble du territoire. L'argile rouge de Safi, riche en oxyde de fer, "
            "produit une terracotta chaude après cuisson. L'argile blanche calcaire de Fès est idéale "
            "pour les émaux opaques aux couleurs vives. L'argile de Tamegroute contient des oxydes "
            "de manganèse qui produisent le vert profond caractéristique après réduction en four. "
            "Le façonnage se décline en plusieurs techniques : le colombinage (superposition de "
            "boudins d'argile) est la technique la plus ancienne, encore pratiquée dans les régions "
            "berbères isolées ; le modelage au tour (dawwara) est utilisé dans les grands centres "
            "urbains depuis l'époque romaine ; le moulage par pression, enfin, permet la production "
            "en série des formes standardisées comme les tagines et les assiettes. "
            "L'engobe — couche de barbotine colorée appliquée avant cuisson — permet d'obtenir des "
            "effets de dégradé et de contraste impossibles à réaliser avec les pigments ordinaires. "
            "La cuisson dans les fours traditionnels à bois (furn) à 700–950°C transforme l'argile "
            "crue en céramique solide ; une deuxième cuisson à plus haute température (1050°C) est "
            "nécessaire pour vitrifier les émaux et les fixer définitivement. "
            "Le polissage à la pierre de galet, pratiqué avant cuisson sur les pièces non émaillées, "
            "donne à la surface une brillance naturelle incomparable — technique typique du Haut Atlas."
        ),
        "symbolisme": (
            "Les motifs décoratifs de la poterie marocaine constituent un système symbolique cohérent "
            "transmis depuis des millénaires. Le losange (tafout en tamazight) symbolise le soleil "
            "dans sa forme féminine et la fertilité — on le retrouve sur les pièces destinées aux "
            "mariages et aux naissances. Le triangle (iziker) représente la montagne, pilier du monde "
            "et demeure des esprits protecteurs. Le zigzag (zfek) évoque l'eau qui coule, source de "
            "vie dans un pays où l'eau est sacrée. La croix (taliwin) représente les quatre directions "
            "cardinales et symbolise l'harmonie cosmique. La main de Fatima (khamsa) repousse "
            "activement le mauvais œil — les pièces ornées de ce motif sont placées à l'entrée "
            "des maisons. L'étoile à 8 branches (khatam Suleïman) est le symbole de la perfection "
            "divine, les 8 branches représentant les 8 portes du paradis. "
            "Les couleurs elles-mêmes sont porteuses de sens : le bleu cobalt de Fès évoque le ciel "
            "divin et la sagesse ; le vert sacré est la couleur du Prophète et de l'Islam ; "
            "l'ocre rouge évoque la terre nourricière du Maroc. Le blanc de l'émail est pureté et "
            "lumière spirituelle. Ces codes symboliques, vivants et actifs dans la création "
            "contemporaine, font de la poterie marocaine bien plus qu'un objet utilitaire : "
            "elle est un support de mémoire collective et de transmission identitaire."
        ),
        "conservation": (
            "La conservation des céramiques marocaines demande quelques précautions simples mais "
            "essentielles. Pour le nettoyage quotidien, utilisez uniquement de l'eau tiède avec "
            "un savon neutre (pH 7) et un chiffon doux en coton — jamais de tampons abrasifs "
            "qui rayeraient définitivement l'émail. Les pièces non vernissées (poterie berbère du "
            "Haut Atlas, poterie de Tamegroute brute) sont légèrement poreuses : ne les plongez "
            "jamais dans l'eau et évitez les liquides acides (jus de citron, vinaigre) qui "
            "tachent irrémédiablement. Pour les pièces alimentaires (tagines, assiettes), vérifiez "
            "l'absence de plomb dans les émaux : les productions artisanales certifiées portent "
            "le label MAROC ARTISANAT depuis 2010. Les tagines en terre cuite traditionnelle "
            "doivent être culottés avant la première utilisation : trempez-les 12 heures dans "
            "l'eau froide, frottez l'intérieur d'huile d'olive et faites chauffer à feu doux "
            "pendant 2 heures. Stockez les pièces dans un endroit sec, à température stable, "
            "à l'abri des chocs thermiques brutaux. Les pièces anciennes et précieuses méritent "
            "un emballage individuel en papier de soie neutre. Pour la restauration d'une pièce "
            "ébréchée, utilisez une résine époxy transparente ; les fissures importantes nécessitent "
            "l'intervention d'un restaurateur spécialisé en céramique archéologique. "
            "N'exposez pas les poteries à l'extérieur en hiver : le gel pénètre dans les pores "
            "et provoque des éclats irréparables. Manipulez les pièces fragiles avec des gants "
            "en coton blanc pour éviter les traces d'acide naturel des doigts."
        ),
        "outils": [
            ("🔄  Tour de potier (dawwara)", "Permet le façonnage rapide et symétrique des pièces céramiques."),
            ("🪨  Galets de polissage", "Donnent à la surface une brillance naturelle avant cuisson."),
            ("🔥  Four traditionnel (furn)", "Cuisson à bois à 700–950 °C, creusé dans la terre ou en brique."),
            ("🖌️  Pinceaux en poils naturels", "Utilisés pour appliquer les pigments (cobalt, oxyde de fer)."),
            ("📐  Moules en plâtre", "Pour les formes répétitives comme les tagines et les assiettes."),
            ("⚗️  Pigments naturels", "Cobalt (bleu), oxyde de cuivre (vert), oxyde de fer (rouge-ocre)."),
        ],
        "regions": [
            ("🌿 Fès", "Capitale mondiale de la poterie vernissée. Le quartier Ain Khail abrite 400+ ateliers."),
            ("🌸 Safi", "Réputée depuis le XVIe siècle pour ses céramiques polychromes aux motifs floraux."),
            ("🟢 Tamegroute", "Poterie au vert profond unique, obtenue grâce aux oxydes de manganèse locaux."),
            ("🏔️ Haut Atlas", "Poterie brute berbère façonnée exclusivement par les femmes, non vernissée."),
            ("🌺 Marrakech", "Fusion andalouse-berbère. Le souk des potiers regorge de créations contemporaines."),
        ],

    },
    "tissage": {
        "emoji": "🪡", "nom": "Le Tissage Marocain",
        "couleur": "#722F37", "couleur2": "#C84B31", "couleur3": "#FFD4B8",
        "histoire": (
            "Le tissage est l'un des artisanats les plus anciens du Maroc, pratiqué depuis plus "
            "de 4 000 ans par les populations berbères du Haut Atlas et du Moyen Atlas. "
            "Les premières traces de tissage au Maroc remontent au IVe millénaire avant J.-C., "
            "retrouvées dans des grottes du Haut Atlas sous forme de fibres de laine carbonisées. "
            "Le tapis marocain est bien plus qu'un objet décoratif : il est le récit d'une vie, "
            "d'une lignée, d'un territoire. Chaque symbole tissé possède une signification "
            "précise — la fécondité, la protection contre le mauvais œil, la mémoire des ancêtres. "
            "Les femmes tisserandes travaillent sur des métiers à tisser horizontaux, transmettant "
            "leur savoir de mère en fille, conservant intacte une mémoire collective millénaire. "
            "Sous les Dynasties Mérinides et Saâdiennes, le tissage connaît son apogée à Rabat, "
            "qui s'impose comme capitale du tapis de prestige grâce à l'afflux d'artisans "
            "andalous chassés d'Espagne au XVIe siècle. Ces derniers apportent les techniques "
            "du nœud symétrique turc et du dessin floral raffiné, enrichissant l'héritage berbère "
            "d'une sophistication géométrique inédite. Le tapis de Rabat devient alors l'un des "
            "objets les plus prisés des cours royales européennes du XVIIe au XIXe siècle."
        ),
        "histoire_suite": (
            "Au XIXe siècle, l'intérêt des Européens pour les arts orientaux provoque une demande "
            "croissante de tapis marocains. Les marchands français et anglais installés à Fès et "
            "à Marrakech organisent la production, normalisant certains motifs pour mieux les "
            "commercialiser. Cette commercialisation a un effet paradoxal : si elle menace "
            "l'authenticité des créations, elle assure aussi la survie économique des ateliers "
            "et la transmission des techniques. Au XXe siècle, le Maroc indépendant crée "
            "l'Ensemble Artisanal et la Direction de l'Artisanat pour protéger et valoriser "
            "le tissage traditionnel. Des coopératives féminines sont établies dans les régions "
            "les plus reculées du Haut Atlas, offrant aux femmes des revenus directs et la "
            "reconnaissance de leur savoir-faire millénaire. Aujourd'hui, des créateurs comme "
            "les femmes d'Azilal ou de Beni Ouarain sont célèbres dans le monde entier — "
            "leurs tapis expressifs, abstraits et insolites se vendent dans les galeries "
            "de design de Paris, Los Angeles et Tokyo à des prix atteignant plusieurs milliers d'euros."
        ),
        "techniques": (
            "La laine de mouton (taghatt) constitue la matière première principale du tissage "
            "marocain. Après la tonte printanière, elle est lavée à l'eau froide pour préserver "
            "ses huiles naturelles, puis cardée avec des cardes à dents d'acier pour aligner "
            "les fibres. Le filage au fuseau (taghzalt) ou au rouet transforme la laine cardée "
            "en fil régulier — les fileuses expérimentées produisent un fil d'une régularité "
            "remarquable, condition essentielle d'un tapis de qualité. La teinture précède "
            "toujours le tissage : dans les grandes coopératives, on utilise encore des teintures "
            "végétales traditionnelles — la garance (rouge), l'indigo (bleu), le henné (orangé), "
            "la grenade (jaune) et le charbon de bois (noir). Les teintures synthétiques modernes "
            "offrent une plus grande variété de couleurs mais n'atteignent jamais la profondeur "
            "et la chaleur des teintures végétales. Le nœud berbère (asymétrique) est le plus "
            "répandu dans les tapis du Haut Atlas : il s'enroule autour d'un seul fil de chaîne "
            "et produit un velours dense et moelleux. Le nœud symétrique (turc ou ghiordes), "
            "introduit par les artisans andalous, est utilisé à Rabat et dans les grandes villes. "
            "La densité du nœuage varie entre 40 000 et 400 000 nœuds par mètre carré — "
            "un tapis fin de Rabat peut contenir jusqu'à 400 000 nœuds et demander une année "
            "entière de travail à deux tisserandes expérimentées."
        ),
        "symbolisme": (
            "La lecture d'un tapis marocain est une expérience herméneutique profonde. "
            "Chaque motif est une phrase d'un langage que seules les femmes de la tribu "
            "savent déchiffrer complètement. Le losange central (tafout) représente la femme "
            "dans sa puissance créatrice et son rôle de gardienne du foyer. Les lignes brisées "
            "en zigzag qui bordent souvent les tapis (zfek) sont associées à l'eau courante, "
            "source de vie et de prospérité dans un pays méditerranéen. Les croix (taliwin) "
            "symbolisent les quatre points cardinaux et invitent la protection divine sur "
            "les quatre horizons. Les étoiles (itran) protègent contre le mauvais œil : "
            "plus elles sont nombreuses dans un tapis, plus la protection est considérée "
            "comme efficace. Les mains de Fatima (khamsa) sont tissées dans les tapis de "
            "mariage pour protéger le nouveau foyer. Les serpents stylisés (izgher) "
            "représentent la fertilité et la régénération. Les couleurs vives — rouge sang, "
            "safran, indigo — ne sont pas seulement esthétiques : elles expriment la joie de "
            "vivre, la générosité et la chaleur de l'accueil berbère. Un tapis offert en cadeau "
            "est le plus beau des présents, car il transporte avec lui des années de travail, "
            "des prières silencieuses et la bénédiction de toutes celles qui l'ont tissé."
        ),
        "conservation": (
            "L'entretien d'un tapis marocain authentique demande attention et régularité. "
            "Aspirez votre tapis dans le sens du poil une fois par semaine avec un aspirateur "
            "à faible puissance, sans brosse rotative qui arracherait les nœuds. Retournez "
            "le tapis et aspirez le verso pour évacuer les poussières incrustées dans la base. "
            "Rotation du tapis de 180° tous les six mois : cela assure une usure uniforme et "
            "évite la décoloration partielle due aux UV sur la zone exposée au soleil. "
            "Protégez votre tapis des rayons UV directs : ils décolorent irrémédiablement "
            "les teintes végétales et rendent la laine cassante. Sous un tapis posé sur carrelage, "
            "disposez un sous-tapis antidérapant en feutre naturel — il absorbe l'humidité et "
            "protège la structure des nœuds. En cas de tache liquide : absorbez immédiatement "
            "avec un chiffon blanc propre en tamponnant (jamais en frottant qui étalerait la tache). "
            "Saupoudrez de sel de table pour absorber le liquide résiduel, laissez agir 2 heures "
            "puis aspirez. Pour les taches grasses, appliquez du talc neutre, laissez 12 heures "
            "et brossez doucement. Lavage annuel recommandé par un professionnel en nettoyage "
            "à sec spécialisé textiles orientaux. Stockage : roulez le tapis avec le velours vers "
            "l'intérieur, jamais plié, et enveloppez-le dans un tissu de coton non traité."
        ),
        "outils": [
            ("🧶  Métier à tisser horizontal", "Traditionnel chez les Berbères nomades, pliable et transportable."),
            ("🪡  Navette (taqqit)", "Fait passer la trame entre les fils de chaîne."),
            ("🪮  Peigne de tissage (mdigg)", "Tasse les rangées de nœuds pour une texture dense et régulière."),
            ("🐑  Cardes à laine", "Démêlent et alignent les fibres de laine avant le filage."),
            ("🔄  Fuseau (taghzalt)", "Tord et file la laine brute en fil solide et régulier."),
            ("✂️  Ciseaux de tonte", "Égalisent la hauteur du velours pour un fini parfait."),
        ],
        "regions": [
            ("🏔️ Beni Ouarain (Moyen Atlas)", "Tapis ivoire à motifs noirs géométriques, les plus prisés à l'international."),
            ("🌄 Taznakht", "Centre de coopératives féminines. Motifs colorés sur fond rouge."),
            ("🏛️ Rabat", "Tapis de ville à nœuds symétriques, héritage ottoman du XVIe siècle."),
            ("⛰️ Haut Atlas (Glaoua)", "Tapis polychromes denses aux couleurs vives et contrastes forts."),
            ("🌿 Azilal", "Tapis expressifs abstraits très recherchés des collectionneurs européens."),
        ],

    },
    "bijoux": {
        "emoji": "🪙", "nom": "La Bijouterie Marocaine",
        "couleur": "#1a3a5c", "couleur2": "#2e6da4", "couleur3": "#D4E8FF",
        "histoire": (
            "La bijouterie marocaine est l'une des traditions orfèvrières les plus riches du "
            "monde islamique, avec une histoire qui s'étend sur plus de trois millénaires. "
            "Les premières parures retrouvées au Maroc remontent au IIIe millénaire avant J.-C. : "
            "des colliers de coquillages perforés et de perles d'ocre rouge découverts dans les "
            "grottes d'Ifri n'Ammar témoignent d'un sens esthétique préhistorique déjà très affirmé. "
            "L'arrivée des Phéniciens au Ier millénaire apporte avec elle les techniques du travail "
            "de l'or et de l'argent — filigrane, granulation, repoussé — qui révolutionnent "
            "la production locale. Sous Rome, les ateliers de Volubilis produisent des fibules "
            "et des bracelets d'un raffinement remarquable. Avec l'islamisation du Maroc au "
            "VIIe siècle, la bijouterie connaît une mutation profonde : l'interdiction islamique "
            "de la représentation figurative oriente toute la création vers la géométrie pure, "
            "l'arabesque et la calligraphie. Les motifs végétaux stylisés (rinceau arabesques) "
            "et les inscriptions coufiques envahissent les surfaces métalliques. "
            "Tiznit, surnommée la capitale du bijou marocain, abrite des centaines d'orfèvres "
            "perpétuant des traditions vieilles de plusieurs siècles. L'argent 999/1000, "
            "le corail rouge de Méditerranée et l'ambre jaune sont les matières nobles de cet art ancestral."
        ),
        "histoire_suite": (
            "Les Saâdiens (XVIe–XVIIe siècle) marquent l'apogée de la bijouterie marocaine de cour : "
            "les sultans font venir les meilleurs orfèvres d'Andalousie, de Perse et d'Égypte pour "
            "créer des parures royales d'une magnificence inouïe. L'or du Soudan, acheminé via les "
            "caravanes transsahariennes, alimente les ateliers marocains pendant trois siècles. "
            "Au XIXe siècle, avec la pénétration coloniale française et espagnole, la bijouterie "
            "berbère se replie sur elle-même, devenant un marqueur d'identité culturelle résistante. "
            "Les femmes amazighes portent leurs bijoux d'argent comme une déclaration d'appartenance "
            "tribale et une affirmation de leur culture face à l'uniformisation. Les grandes fibules "
            "rondes (tizerzaï), les lourds colliers de corail et les bracelets à bossettes deviennent "
            "les symboles de la résistance culturelle amazighe. Aujourd'hui, la bijouterie marocaine "
            "vit une renaissance créative portée par une nouvelle génération d'orfèvres qui "
            "associent les techniques ancestrales à des formes contemporaines. Des créateurs comme "
            "Fatima-Zahra Bennis à Casablanca ou les ateliers collectifs de Tiznit exportent "
            "leurs créations dans les musées et galeries du monde entier."
        ),
        "techniques": (
            "L'argent 999/1000 est le métal noble par excellence de la bijouterie berbère. "
            "Il est travaillé selon cinq techniques principales. La ciselure (naqqche) consiste "
            "à graver le métal à froid avec des burins de différentes formes — le ciseleur trace "
            "d'abord le dessin au stylet, puis frappe le burin au marteau pour creuser les sillons "
            "qui formeront le motif. Le filigrane (sharabia) est une technique d'une finesse "
            "extrême : des fils de métal étirés à l'extrême finesse sont soudés en motifs "
            "géométriques ajourés d'une légèreté arachnéenne. La granulation consiste à souder "
            "de minuscules billes de métal sur la surface pour créer des effets de texture. "
            "Le repoussé (tikniwt) permet de modeler des formes en relief en travaillant le métal "
            "par l'envers sur une surface molle (bois, bitume). Le niello (khal) est un alliage "
            "noir (argent, cuivre, soufre) fondu dans les gravures pour les remplir et créer "
            "un contraste maximal entre le métal et le décor. L'émaillage cloisonné, technique "
            "importée d'Andalousie, consiste à remplir des alvéoles métalliques d'émaux colorés "
            "fondus au four. Le sertissage des pierres précieuses (corail, grenat, turquoise, "
            "ambre) complète la palette décorative — les pierres ne sont jamais taillées à "
            "facettes mais en cabochon, forme qui maximise leur présence visuelle et symbolique."
        ),
        "symbolisme": (
            "Dans la tradition berbère, le bijou n'est pas qu'un ornement : c'est un talisman, "
            "un document social, un récit identitaire porté sur soi. La fibule (tizerzaï) est "
            "la grande broche ronde qui agrafait autrefois le burnous ou le haïk : sa forme "
            "circulaire symbolise le soleil, et les motifs gravés indiquent le statut marital "
            "et tribal de celle qui la porte. Un homme connaissant les codes pouvait 'lire' "
            "sur une femme son origine tribale, sa condition de femme mariée ou célibataire, "
            "son niveau de richesse. La main de Fatima (khamsa) est le bijou-talisman universel "
            "du Maroc : ses cinq doigts représentent les cinq piliers de l'Islam, mais aussi, "
            "dans la tradition préislamique, les cinq sens protégés du mauvais œil. "
            "Le corail rouge est la pierre de la vie et de la protection — sa couleur évoque "
            "le sang, donc la vie — et on l'offre aux bébés pour les protéger des maladies. "
            "L'ambre jaune (kahraman) absorbe les énergies négatives et apaise l'anxiété : "
            "les femmes en période de grossesse portent toujours un collier d'ambre. "
            "Les inscriptions coraniques gravées dans les bijoux (basmala, shahada) en font "
            "de véritables boucliers spirituels portés contre le corps."
        ),
        "conservation": (
            "L'entretien des bijoux marocains varie selon leur matière et leur finition. "
            "Pour l'argent : nettoyez avec un mélange de bicarbonate de soude et d'eau tiède "
            "appliqué avec une brosse à dents souple, ou immergez le bijou 5 minutes dans "
            "une solution d'eau bouillante, bicarbonate et aluminium — l'argent retrouve "
            "instantanément son éclat. Séchez immédiatement avec un chiffon doux. Pour prévenir "
            "l'oxydation, rangez l'argent dans des sachets en flanelle ou des boîtes hermétiques "
            "avec un petit sachet de silice. Évitez le contact avec les parfums, laques et "
            "produits cosmétiques qui oxydent l'argent chimiquement. Pour le corail : nettoyez "
            "uniquement à l'eau tiède douce avec un chiffon doux — jamais de produits acides "
            "ni ultrasoniques qui fragilisent la structure du corail. Évitez l'exposition "
            "prolongée au soleil qui décolore le corail rouge. Pour l'ambre : nettoyez avec "
            "un chiffon légèrement humide, séchez immédiatement. L'ambre craint les températures "
            "élevées (voiture en été) qui peuvent le fissurer. Un léger frottement avec "
            "quelques gouttes d'huile d'olive ravive son éclat naturel. "
            "Rangez chaque bijou séparément pour éviter les rayures — l'argent est mou et "
            "se raye facilement au contact d'autres métaux. Faites inspecter régulièrement "
            "les sertissages par un orfèvre pour éviter la perte de pierres."
        ),
        "outils": [
            ("⚒️  Burin de ciselure (mikchach)", "Grave et sculpte le métal à froid en motifs géométriques."),
            ("🔨  Marteau d'orfèvre", "Façonne, aplatit et courbe les feuilles de métal."),
            ("🔧  Étau de bijoutier", "Maintient la pièce immobile pendant le travail fin."),
            ("🔥  Chalumeau de soudure", "Assemble les éléments par soudure à l'argent."),
            ("🪨  Pierre de touche", "Permet de vérifier l'authenticité et la pureté de l'argent."),
            ("📐  Lime et papier abrasif", "Finissent et polissent la surface pour un éclat maximal."),
        ],
        "regions": [
            ("🌿 Tiznit", "Capitale nationale du bijou en argent. Souk des orfèvres célèbre dans le monde entier."),
            ("🏔️ Anti-Atlas", "Bijoux en argent massif aux formes archaïques, directement issus de la tradition berbère."),
            ("🌺 Marrakech", "Bijoux urbains mêlant or et argent avec pierres fines — ambre, grenat, turquoise."),
            ("🌸 Fès", "Bijouterie de luxe en or filigrane très fin, héritage andalou de haute facture."),
            ("🏝️ Taroudant", "Bijoux nomades robustes, souvent agrémentés de dattes d'argent et de corail rouge."),
        ],

    },
    "bois": {
        "emoji": "🪵", "nom": "Le Bois Sculpté",
        "couleur": "#3B2314", "couleur2": "#7B5E3B", "couleur3": "#F5E6D3",
        "histoire": (
            "Le travail du bois est au cœur de la civilisation marocaine depuis des millénaires. "
            "Les premières traces de menuiserie au Maroc remontent à l'époque romaine, "
            "dans les ateliers de Volubilis où des charpentiers locaux travaillaient le cèdre "
            "de l'Atlas pour les toitures des basiliques et des temples. Mais c'est avec "
            "l'islamisation et la construction des premières mosquées au VIIe siècle que "
            "la sculpture sur bois connaît son véritable essor. La mosquée Qarawiyyin de Fès "
            "(fondée en 859), considérée comme la plus ancienne université du monde encore en "
            "activité, possède des boiseries sculptées d'une complexité géométrique stupéfiante "
            "— ses plafonds à caissons en cèdre peint sont inégalés dans tout le monde islamique. "
            "Sous les Almoravides (XIe–XIIe siècle), les artisans andalous apportent les techniques "
            "de la sculpture en bas-relief et du moucharabieh — ces grilles ajourées en bois "
            "tourné qui permettent aux femmes d'observer sans être vues et diffusent une lumière "
            "filtrée d'une grande beauté architecturale. Les plafonds à caissons peints des "
            "palais mérinides de Fès témoignent d'un savoir-faire exceptionnel."
        ),
        "histoire_suite": (
            "Les Mérinides (XIIIe–XVe siècle) portent la sculpture sur bois à son sommet absolu. "
            "La médersa Bou Inania de Fès (1350–1357), la médersa Ben Youssef de Marrakech — "
            "ces joyaux de l'architecture mérinide mobilisent des centaines de charpentiers, "
            "sculpteurs et peintres pendant des décennies entières. Les plafonds en cèdre peint "
            "à la polychromie végétale, les portes monumentales en noyer ciselé et les "
            "moucharabiehs en bois tourné constituent des ensembles décoratifs d'une cohérence "
            "esthétique saisissante. Essaouira développe au XVIIIe siècle une spécialité unique : "
            "la marqueterie de thuya (Tetraclinis articulata), conifère endémique du Maroc "
            "occidental dont les loupes et les racines présentent des veines naturelles d'une "
            "beauté incomparable. Deux siècles plus tard, Essaouira compte toujours plus de "
            "800 ateliers dans sa médina, produisant des objets de marqueterie exportés dans "
            "le monde entier. Aujourd'hui, les jeunes menuisiers marocains associent les "
            "techniques ancestrales à des designs contemporains épurés, créant des meubles "
            "et objets qui séduisent les marchés de design international."
        ),
        "techniques": (
            "Les essences nobles marocaines offrent une palette de matières incomparable. "
            "Le thuya (Tetraclinis articulata) est le conifère endémique d'Essaouira : "
            "son bois, très dense et dur, présente des loupes (ronces) aux veines naturelles "
            "tourbillonnantes d'une beauté rare. Sa forte teneur en huiles naturelles le rend "
            "naturellement imputrescible et lui confère un parfum envoûtant persistant des décennies. "
            "Le cèdre de l'Atlas, léger et facile à travailler, orne les plafonds des palais royaux "
            "depuis l'Antiquité. Son bois clair et straight-grained est idéal pour les grandes "
            "menuiseries architecturales. L'arganier du Souss offre un bois extrêmement dur "
            "aux reflets dorés après polissage — rare et précieux, il est utilisé pour les "
            "pièces de prestige. La marqueterie de thuya (tarsia) est la technique la plus "
            "spectaculaire d'Essaouira : des fragments de bois contrastés (thuya clair et foncé, "
            "citronnier, ébène) sont assemblés sur un fond selon des motifs géométriques ou "
            "floraux élaborés. La sculpture directe (naqqche) enlève la matière avec des "
            "ciseaux et gouges pour créer des reliefs. Le moucharabieh est une technique unique : "
            "des centaines de petites pièces en bois tourné sont assemblées sans colle ni clous "
            "en panneaux ajourés d'une géométrie parfaite."
        ),
        "symbolisme": (
            "La géométrie est au cœur de l'art du bois sculpté marocain. Loin d'être de simples "
            "ornements, les motifs géométriques des boiseries marocaines constituent une "
            "méditation visuelle sur la structure de l'univers tel que l'Islam le conçoit. "
            "L'étoile à 8 branches (khatam Suleïman) est le motif central par excellence : "
            "ses 8 branches représentent les 8 portes du paradis et expriment la perfection "
            "divine rayonnant en toutes directions. Les entrelacs géométriques infinis (twassel) "
            "évoquent l'unicité et l'infinité divines — leur répétition sans fin représente "
            "l'absence de commencement et de fin propre à l'éternité divine. La rosace (wardiyya) "
            "est un cercle subdivisé en pétales réguliers — métaphore du soleil rayonnant et "
            "de la lumière divine éclairant le monde. Les calligraphies coufiques intégrées "
            "aux frises de boiserie inscrivent physiquement la parole divine dans l'espace "
            "architectural. Lire une grande porte sculptée d'une mosquée mérinide, c'est "
            "lire une prière en trois dimensions — une méditation géométrique qui engage "
            "l'œil, l'esprit et le cœur dans un même mouvement de contemplation."
        ),
        "conservation": (
            "La conservation des pièces en bois sculpté marocain demande des soins réguliers "
            "adaptés à chaque essence. Pour le thuya d'Essaouira : appliquez une fine couche "
            "de cire d'abeille naturelle (ou d'huile de noix de coco) deux fois par an avec "
            "un chiffon doux. Frottez dans le sens du grain et laissez pénétrer 24 heures "
            "avant de polir avec un chiffon propre. Cette opération nourrit le bois, prévient "
            "les craquelures et ravive les veines naturelles. Pour le cèdre peint (plafonds, "
            "mobilier) : dépoussiérez avec un pinceau fin à poils souples — jamais d'eau "
            "ni de produits liquides sur les peintures anciennes. En cas de détérioration "
            "des polychromies, faites appel à un restaurateur spécialisé. "
            "Problèmes courants et solutions : les xylophages (vrillettes, capricornes) sont "
            "les pires ennemis du bois marocain. En cas d'infestation (petits trous circulaires, "
            "poussière de sciure), traitez immédiatement à l'aide d'un produit insecticide "
            "xylophène injecté dans les galeries. En préventif, une couche de xylophène "
            "appliquée au pinceau tous les 5 ans protège efficacement. Protégez les bois clairs "
            "(thuya, citronnier) des UV par des vitres filtrantes — le soleil direct jaunit "
            "et fragilise rapidement les fibres. Restauration : utilisez uniquement des chevilles "
            "en bois et des colles naturelles (colle de poisson, caséine) pour les réparations "
            "— jamais de colles synthétiques qui bloquent les mouvements naturels du bois."
        ),
        "outils": [
            ("🪚  Scie à chantourner", "Découpe les formes géométriques complexes avec précision."),
            ("🔨  Maillet de sculpteur", "Frappe les ciseaux pour enlever la matière progressivement."),
            ("🪛  Ciseaux à bois (naqqche)", "Ciselure directe, enlèvement de matière pour les reliefs."),
            ("🔄  Tour à bois", "Tournage des colonnes, pieds de meubles et objets cylindriques."),
            ("🪵  Rabot et plane", "Aplanissent et lissent les surfaces avant la décoration."),
            ("✨  Cire d'abeille naturelle", "Finalise et protège le bois, lui donnant son brillant naturel."),
        ],
        "regions": [
            ("🌊 Essaouira", "Capitale mondiale de la marqueterie de thuya. 800+ ateliers dans la médina."),
            ("🌸 Fès", "Plafonds à caissons en cèdre peint, portes sculptées et moucharabiehs monumentaux."),
            ("🌺 Marrakech", "Portes en noyer sculpté, meubles incrustés d'ivoire végétal et os de chameau."),
            ("🏛️ Tétouan", "Tradition andalouse des boiseries peintes aux motifs floraux raffinés."),
            ("⛰️ Ifrane", "Menuiserie en cèdre de l'Atlas pour les chalets et mobilier d'altitude."),
        ],

    },
    "maroquinerie": {
        "emoji": "🎨", "nom": "La Maroquinerie Marocaine",
        "couleur": "#3B1F0A", "couleur2": "#8B4513", "couleur3": "#FFE4C4",
        "histoire": (
            "La tannerie Chouara de Fès est l'un des sites industriels les plus anciens du monde, "
            "fondée au XIe siècle sous les Almoravides. Les peaux y sont tannées selon des "
            "procédés remontant au Moyen Âge, sans aucun produit chimique. Cette tannerie est "
            "classée parmi les sites du patrimoine industriel mondial. Le cuir marocain — "
            "appelé maroquin — a donné son nom à toute une industrie mondiale : au XVIIe siècle, "
            "les maisons parisiennes de reliure importaient le maroquin de Fès pour relier les "
            "plus beaux livres de la bibliothèque royale française. Louis XIV possédait plusieurs "
            "centaines de volumes reliés en maroquin de Fès. La babouche (belgha), les poufs, "
            "les sacs et les reliures de livres exportés vers le monde entier témoignent d'une "
            "maîtrise incomparable du cuir tanné végétal. Le processus de tannage végétal marocain, "
            "utilisant le tan de mimosa et la noix de galle, produit un cuir d'une souplesse "
            "et d'une durabilité incomparables aux cuirs tannés chimiquement modernes. "
            "À Marrakech, les souks de la maroquinerie bruissent du bruit des marteaux et "
            "embaument le cuir travaillé à la main depuis des siècles."
        ),
        "histoire_suite": (
            "Sous les Saâdiens (XVIe–XVIIe siècle), la maroquinerie marocaine connaît son "
            "apogée commerciale. Les caravanes chargées de maroquin coloré rayonnent depuis "
            "Fès vers l'Europe, l'Afrique subsaharienne et le Moyen-Orient. La babouche "
            "devient l'export le plus emblématique : elle est portée dans toutes les cours "
            "royales du monde islamique. Au XIXe siècle, la pénétration commerciale européenne "
            "introduit de nouvelles formes (sacs à main, portefeuilles, ceintures) qui "
            "viennent enrichir le répertoire traditionnel marocain. Les maroquiniers de Fès "
            "et de Marrakech s'adaptent brillamment, créant des hybrides culturels qui "
            "séduisent les marchés occidentaux sans trahir la qualité artisanale ancestrale. "
            "Aujourd'hui, des marques de luxe mondiales — Hermès, Louis Vuitton, Gucci — "
            "font régulièrement appel aux tanneries marocaines pour leur savoir-faire unique "
            "en matière de tannage végétal. Certains ateliers de Fès fournissent du cuir "
            "à des maisons de couture dont les clients ne savent pas que leur sac à 5 000 € "
            "a été tanné dans une cuve médiévale de la médina de Fès."
        ),
        "techniques": (
            "Le processus de tannage végétal de Fès est une symphonie chimique et physique "
            "en plusieurs actes. Première étape : le trempage en chaux vive (5 à 7 jours) "
            "décompose les poils et la couche épidermique de la peau brute. Les peaux "
            "émergent blanches et gonflées, prêtes pour la dépilation manuelle. Deuxième "
            "étape : le déchaullage dans un bain d'ammoniaque de pigeon (l'ammoniaque "
            "neutralise la chaux) puis le confitage (bain d'enzymes naturelles) amollit "
            "les fibres. Troisième étape : le tannage végétal dans des cuves de tan de "
            "mimosa ou de sumac pendant 15 à 30 jours — les tanins végétaux pénètrent "
            "dans les fibres de collagène et les stabilisent définitivement. Quatrième "
            "étape : la teinture dans des cuves de colorants naturels. Le rouge safran "
            "(curcuma + cochenille), le jaune (grenade), l'indigo (bleu), le vert (mélange "
            "indigo-curcuma) constituent la palette traditionnelle. La teinture à la main "
            "permet des dégradés, des effets de vieillissement et des nuances impossibles "
            "à reproduire industriellement. Les techniques décoratives incluent le repoussé "
            "(estampage de motifs à l'aide de matrices en métal), la broderie de fils d'or "
            "et d'argent (tatriz) sur les babouches de fête, et la pyrogravure pour les "
            "motifs fins sur cuir épais."
        ),
        "symbolisme": (
            "Dans la culture marocaine, le cuir est porteur d'une symbolique profonde liée "
            "à la transformation et à la noblesse de la matière. La couleur jaune safran "
            "de la babouche traditionnelle de Fès signale l'appartenance à la bourgeoisie "
            "citadine (fassia) — porter des babouches jaunes était historiquement un privilège "
            "des habitants de la médina de Fès, les citadins (hadari) par opposition aux "
            "ruraux (aarubi). Le rouge vif des babouches de cérémonie (mariages, fêtes) "
            "exprime la passion, la vitalité et l'appartenance au domaine du sacré. "
            "Le blanc naturel est réservé aux objets de culte et aux espaces religieux. "
            "La babouche marocaine est elle-même une œuvre d'ingénierie textuelle : "
            "sans talon, à bout légèrement pointu relevé, elle se glisse et se déchausse "
            "facilement — pratique essentielle dans une culture où l'on se déchausse "
            "à l'entrée des maisons et des mosquées. Son absence de talon signifie que "
            "l'on ne peut ni courir ni s'éloigner précipitamment — invitation implicite "
            "à la lenteur, à la contemplation, à l'hospitalité. Le pouf marocain (atbouk) "
            "est devenu l'un des objets d'exportation les plus populaires — sa forme "
            "cylindrique rappelle les coussins des salons andalous du Xe siècle."
        ),
        "conservation": (
            "L'entretien du cuir marocain tanné végétal est simple mais régulier. "
            "Nettoyage quotidien : un chiffon légèrement humide suffit pour enlever "
            "la poussière et les légères salissures. Évitez les chiffons synthétiques "
            "qui peuvent rayer le grain du cuir. Nourrissage bimestriel : appliquez "
            "une crème nourrissante spéciale cuir tanné végétal (à base de lanoline ou "
            "de cire carnauba) avec un chiffon circulaire. Cette opération prévient le "
            "dessèchement et les craquelures, nourrit les fibres de collagène et ravive "
            "les couleurs. En cas de mouillage accidentel : ne séchez jamais près d'une "
            "source de chaleur directe (radiateur, soleil) qui durcirait et craquerait "
            "définitivement le cuir. Tamponnez doucement l'excès d'eau avec un chiffon "
            "absorbant et laissez sécher à température ambiante, idéalement en bourrant "
            "le sac de papier journal pour maintenir sa forme. Rayures superficielles : "
            "frottez doucement avec le doigt — la chaleur corporelle suffit souvent à "
            "faire disparaître les rayures légères dans le cuir tanné végétal. "
            "Rangement : bourrrez les sacs de papier de soie neutre pour maintenir leur "
            "forme. Rangez dans une housse en tissu de coton, jamais en plastique qui "
            "provoque la condensation et la moisissure. Babouches : renouvelez régulièrement "
            "la semelle intérieure en cuir (disponible chez tous les maroquiniers du souk)."
        ),
        "outils": [
            ("🧵  Aiguille de sellier", "Solide et courbe, permet le piquage à la main du cuir épais."),
            ("🔪  Tranchet", "Découpe le cuir avec précision selon les gabarits en carton."),
            ("🪨  Poinçon à tracer", "Marque les lignes de couture et les motifs à graver."),
            ("🔨  Maillet en bois", "Frappe le poinçon pour graver les motifs en relief."),
            ("📐  Gabarits de découpe", "Assurent la régularité des pièces coupées."),
            ("✨  Cire naturelle de finition", "Protège et nourrit le cuir, lui donnant sa souplesse durable."),
        ],
        "regions": [
            ("🌸 Fès", "La tannerie Chouara, site du patrimoine mondial, fournit 50% du cuir marocain."),
            ("🌺 Marrakech", "Souk des babouchiers, capitale des poufs et des sacs en cuir tanné végétal."),
            ("🏛️ Rabat", "Maroquinerie fine, reliures et articles de bureau pour l'administration royale."),
            ("🌿 Meknès", "Cuir de chèvre souple pour les reliures de livres coraniques et les portefeuilles."),
            ("🏔️ Tétouan", "Tradition de la broderie sur cuir héritée des artisans andalous."),
        ],

    },
    "zellige": {
        "emoji": "🪔", "nom": "Le Zellige Marocain",
        "couleur": "#0d4f3c", "couleur2": "#1a8a6e", "couleur3": "#C8F0E8",
        "histoire": (
            "Le zellige est l'une des formes d'art décoratif les plus sophistiquées de la "
            "civilisation islamique, et l'un des arts marocains les plus reconnus dans le monde. "
            "Né en Andalousie sous le califat de Cordoue (VIIIe–XIe siècle), il fut introduit "
            "au Maroc par les Almoravides et perfectionné sous les Mérinides qui l'élevèrent "
            "à un niveau de complexité mathématique jamais atteint. Mais les racines du "
            "travail de la mosaïque sont encore plus anciennes au Maroc : les fouilles de "
            "Volubilis ont mis au jour des mosaïques romaines du IIe siècle après J.-C., "
            "avec des tesselles de marbre et de calcaire arrangées en motifs géométriques "
            "complexes — première expression du goût marocain pour la géométrie décorative. "
            "Avec l'islamisation, la prohibition de la figure humaine dans les espaces "
            "religieux orientera toute cette énergie créatrice vers la géométrie pure "
            "et l'arabesque. Les premiers zelliges islamiques marocains apparaissent au "
            "XIe siècle dans les grandes mosquées almoravides de Marrakech et de Fès. "
            "La médersa Bou Inania de Fès (1350–1357) en est le chef-d'œuvre absolu : "
            "ses lambris de zellige couvrent plusieurs centaines de mètres carrés de murs "
            "avec une précision géométrique qui défie l'entendement."
        ),
        "histoire_suite": (
            "Les Saâdiens (XVIe–XVIIe siècle) transplantent le zellige à Marrakech où il "
            "orne le palais Badi (1578), considéré à son époque comme la huitième merveille "
            "du monde. Les ambassadeurs étrangers qui le visitèrent en firent des descriptions "
            "dithyrambiques — les sols de zellige vert et blanc, les fontaines de marbre "
            "enchâssées de mosaïque dorée dépassaient tout ce qu'ils avaient pu voir dans "
            "les palais européens. Sous les Alaouites (XVIIe siècle à nos jours), le zellige "
            "reste l'art décoratif officiel du Maroc royal. Moulay Ismaïl fait venir les "
            "meilleurs zelligistes de Fès pour orner son immense palais de Meknès. "
            "Au XXe siècle, Hassan II confie à des centaines d'artisans la réalisation "
            "de la Grande Mosquée Hassan II de Casablanca (1993) — le plus grand espace "
            "orné de zellige jamais réalisé, avec plus de 10 000 m² de mosaïques. "
            "Inscrit au patrimoine culturel immatériel de l'UNESCO en 2014, le zellige "
            "connaît aujourd'hui une renaissance mondiale : des architectes de renom "
            "l'intègrent dans des projets contemporains sur tous les continents."
        ),
        "techniques": (
            "La fabrication d'un vrai zellige artisanal de Fès est un processus de plusieurs "
            "semaines faisant intervenir quatre métiers distincts. L'argile blanche calcaire "
            "de la région de Fès est préparée avec soin : triée, malaxée, débarrassée de ses "
            "impuretés, elle est mise en plaques de 10×10 cm et séchée à l'air libre "
            "pendant 5 à 7 jours. Première cuisson au four à bois (biscuit) à 950–1050°C "
            "pendant 8 à 12 heures — le carreau devient solide mais encore poreux, "
            "prêt à recevoir les émaux. Application des émaux colorés (mina) : "
            "cobalt (bleu de Fès), oxyde de cuivre (vert), antimoine (jaune), "
            "oxyde de manganèse (noir), étain (blanc opaque). Chaque couleur est appliquée "
            "séparément et cuite une deuxième fois à 850–950°C pour fixer l'émail en surface. "
            "Vient ensuite l'étape la plus difficile et la plus spectaculaire : la découpe "
            "à la marteline (ta'jira), marteau-ciseau à lame en acier trempé. Le zelligiste "
            "tient le carreau émaillé entre ses genoux et frappe avec une précision absolue "
            "pour obtenir les 30+ formes géométriques standards (étoile, triangle, "
            "hexagone, losange, croix, frise). Un zelligiste expérimenté produit jusqu'à "
            "400 tesselles par jour — la réalisation d'un grand panneau peut prendre des mois."
        ),
        "symbolisme": (
            "Le zellige est une théologie géométrique, une représentation spatiale de la "
            "vision islamique du cosmos. Ses motifs géométriques ne sont pas de simples "
            "ornements : ils constituent une méditation visuelle sur la structure divine "
            "de l'univers. L'entrelacs infini (twassel) qui court sur les lambris des mosquées "
            "évoque l'unicité divine (tawhid) — Dieu est Un, sans commencement ni fin, "
            "et sa présence imprègne tout l'univers comme l'entrelacs imprègne tout l'espace "
            "du lambris. L'étoile à 8 branches (khatam Suleïman) est le symbole central "
            "du zellige : ses 8 branches représentent les 8 portes du paradis et expriment "
            "la perfection divine rayonnant en toutes directions. La rosace centrale est "
            "le nombril du monde, point d'où rayonne la lumière divine. La couleur verte "
            "sacrée (akhdar) est omniprésente dans les mosquées et mausolées — c'est la "
            "couleur du Prophète, du paradis et de l'espoir. Le bleu cobalt de Fès évoque "
            "la sagesse, la protection et le ciel divin. Le blanc de l'émail stannifère "
            "est pureté absolue et lumière spirituelle. Contempler un panneau de zellige, "
            "c'est faire l'expérience d'une méditation silencieuse — l'œil se perd dans "
            "les entrelacs répétitifs et accède à un état de contemplation proche de la prière."
        ),
        "conservation": (
            "L'entretien du zellige authentique demande des précautions adaptées à la nature "
            "calcaire et poreuse de ce matériau. Nettoyage courant : nettoyez avec de l'eau "
            "chaude et un savon neutre (pH 7) appliqué avec une brosse douce. Rincez "
            "abondamment et séchez immédiatement — l'eau stagnante dans les joints de chaux "
            "provoque des efflorescences blanchâtres (dépôts calcaires) difficiles à éliminer. "
            "Évitez absolument tous les produits acides (vinaigre, jus de citron, nettoyants "
            "anticalcaires) qui attaquent chimiquement la chaux des joints et dissolvent "
            "progressivement les émaux. Protection annuelle : appliquez une cire de protection "
            "pour marbre et pierre calcaire une fois par an — elle imperméabilise les pores "
            "et facilite l'entretien courant. Pour les sols de zellige à fort passage, "
            "une application tous les 6 mois est recommandée. Réparation : en cas de "
            "tesselle cassée ou décollée, faites appel à un artisan zelligiste pour "
            "la remplacer par une pièce identique (même couleur, même épaisseur, "
            "même forme) rejointoyée au mortier de chaux compatible. Reconnaître "
            "un vrai zellige artisanal : légères variations de couleur et d'épaisseur "
            "entre les pièces (preuve du façonnage manuel), joints de mortier visibles "
            "de 1 à 2 mm, face arrière rugueuse et irrégulière, légères ondulations "
            "de surface caractéristiques du travail à la main."
        ),
        "outils": [
            ("🔨  Marteline (ta'jira)", "Marteau-ciseau spécial pour tailler les tesselles à la main."),
            ("📐  Gabarits de forme", "Modèles en métal ou bois pour les 30+ formes géométriques standard."),
            ("🪣  Mortier de chaux", "Jointoie les pièces et assure la fixation au mur ou au sol."),
            ("📏  Niveau et équerre", "Garantissent la planéité parfaite des panneaux assemblés."),
            ("🎨  Émaux colorés (mina)", "Cobalt (bleu), cuivre (vert), antimoine (jaune), manganèse (noir)."),
            ("🔥  Four à faïence", "Double cuisson à 950–1050 °C pour durcir et fixer les émaux."),
        ],
        "regions": [
            ("🌸 Fès", "Capitale mondiale du zellige. Le quartier Ain Nokbi concentre 200+ ateliers de zelligistes."),
            ("🏛️ Meknès", "Zellige royal de la ville impériale, ornant les mausolées et portes monumentales."),
            ("🌊 Casablanca", "Grande Mosquée Hassan II — zellige moderne intégrant de nouvelles palettes de couleurs."),
            ("🌺 Marrakech", "Zellige des palais et riads, souvent associé au tadelakt pour les salles de bain."),
            ("🏛️ Rabat", "Zellige des institutions officielles et de la Tour Hassan, symbole national."),
        ],

    },
}

# ════════════════════════════════════════
# DOC PDF CONTENT (4 pages each)
# ════════════════════════════════════════
def build_doc_content_from_guide(art_key):
    gdata = GUIDE_DEFAULT.get(art_key, {})
    if not gdata:
        return None
    return {
        "titre": gdata["nom"],
        "sous_titre": f"Guide complet TAWURI — Patrimoine Artisanal Marocain",
        "pages": [
            ("Section 1 — Histoire & origines", gdata.get("histoire", "") + "\n\n" + gdata.get("histoire_suite", "")),
            ("Section 2 — Matières & techniques", gdata.get("techniques", "")),
            ("Section 3 — Symbolisme & décors", gdata.get("symbolisme", "")),
            ("Section 4 — Conservation & entretien", gdata.get("conservation", "")),
        ]
    }

# ════════════════════════════════════════
# PDF GÉNÉRATION
# ════════════════════════════════════════
def generer_pdf_creatif(art_key: str, save_path: str) -> bool:
    if not REPORTLAB_OK:
        return False
    data = build_doc_content_from_guide(art_key)
    if not data:
        return False
    accent_hex, accent2_hex = COLOR_MAP.get(art_key, ("#1a3a2a", "#2f6847"))
    C_ACCENT = HexColor(accent_hex)
    C_ACCENT2 = HexColor(accent2_hex)
    C_BG = HexColor("#faf7f0")
    C_TXT = HexColor("#1a1a1a")
    C_MUTED_H = HexColor("#666666")
    C_GOLD_H = HexColor("#c9a84c")
    C_WHITE_H = HexColor("#ffffff")
    body_style = ParagraphStyle("Body", fontName="Helvetica", fontSize=10.5, leading=17,
                                textColor=C_TXT, alignment=TA_JUSTIFY, spaceAfter=5)
    bullet_style = ParagraphStyle("Bullet", fontName="Helvetica", fontSize=10.5, leading=17,
                                  textColor=C_TXT, leftIndent=18, bulletIndent=4, spaceAfter=3)
    W, H = A4

    def on_page(c, doc):
        c.setFillColor(C_BG); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(C_ACCENT); c.rect(0, 0, 6 * mm, H, fill=1, stroke=0)
        c.setFillColor(C_GOLD_H); c.rect(0, H - 28 * mm, 6 * mm, 10 * mm, fill=1, stroke=0)
        c.setFillColor(C_ACCENT); c.rect(6 * mm, 0, W - 6 * mm, 11 * mm, fill=1, stroke=0)
        c.setFillColor(C_GOLD_H); c.setFont("Helvetica-Bold", 7)
        c.drawString(14 * mm, 4 * mm, f"TAWURI — {data['titre'].upper()}")
        c.setFillColor(HexColor("#d4c9b0")); c.setFont("Helvetica", 7)
        c.drawRightString(W - 10 * mm, 4 * mm,
                          f"Page {doc.page}  |  TAWURI  |  {datetime.date.today().strftime('%B %Y')}")

    def on_cover(c, doc):
        c.setFillColor(C_ACCENT); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(C_GOLD_H); c.rect(0, H * 0.38, W, 2 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor("#0a1a10")); c.rect(0, 0, W, 40 * mm, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 64); c.setFillColor(C_GOLD_H)
        c.drawString(18 * mm, H - 52 * mm, EMOJI_MAP.get(art_key, "◆"))
        c.setFont("Helvetica-Bold", 38); c.setFillColor(C_WHITE_H)
        mots = data["titre"].split()
        c.drawString(18 * mm, H - 78 * mm, " ".join(mots[:3]))
        if len(mots) > 3:
            c.drawString(18 * mm, H - 96 * mm, " ".join(mots[3:]))
        c.setFont("Helvetica-Oblique", 13); c.setFillColor(HexColor("#d4c9b0"))
        c.drawString(18 * mm, H - 116 * mm, data.get("sous_titre", ""))
        c.setStrokeColor(C_GOLD_H); c.setLineWidth(1.5)
        c.line(18 * mm, H - 140 * mm, W - 18 * mm, H - 140 * mm)
        c.setFont("Helvetica", 10); c.setFillColor(HexColor("#a8c4b0"))
        c.drawString(18 * mm, H - 155 * mm, f"Guide complet en {len(data['pages'])} sections")
        c.setFont("Helvetica-Bold", 9); c.setFillColor(C_GOLD_H)
        c.drawString(18 * mm, 22 * mm, "TAWURI")
        c.setFont("Helvetica", 9); c.setFillColor(HexColor("#a8c4b0"))
        c.drawString(18 * mm, 12 * mm, f"© TAWURI {datetime.date.today().year}")

    from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, NextPageTemplate
    LEFT = 1.8 * cm + 8 * mm
    RIGHT = 1.8 * cm
    TOP = 1.8 * cm
    BOT = 1.8 * cm + 12 * mm
    doc = BaseDocTemplate(save_path, pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
                          topMargin=TOP, bottomMargin=BOT, title=data["titre"], author="TAWURI")
    cover_frame = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="cover")
    content_frame = Frame(LEFT, BOT, W - LEFT - RIGHT, H - TOP - BOT, leftPadding=0, rightPadding=0,
                          topPadding=0, bottomPadding=0, id="content")
    doc.addPageTemplates([PageTemplate(id="Cover", frames=[cover_frame], onPage=on_cover),
                          PageTemplate(id="Content", frames=[content_frame], onPage=on_page)])
    story = [NextPageTemplate("Content"), PageBreak()]
    label_style = ParagraphStyle("Lbl", fontName="Helvetica-Bold", fontSize=8, leading=12,
                                  textColor=C_MUTED_H, spaceAfter=2)
    story.append(Paragraph("SOMMAIRE", label_style))
    story.append(HRFlowable(width="100%", thickness=1, color=C_ACCENT, spaceAfter=8))
    for i, (t, _) in enumerate(data["pages"], 1):
        story.append(Paragraph(f"<b>{i}.</b>  {t}",
                                ParagraphStyle(f"toc{i}", fontName="Helvetica", fontSize=10, leading=18,
                                               textColor=C_TXT, leftIndent=8)))
    story.append(Spacer(1, 20))
    for sec_num, (titre_sec, contenu) in enumerate(data["pages"], 1):
        if sec_num > 1:
            story.append(PageBreak())
        hd = [[Paragraph(f"<b>{sec_num}</b>",
                          ParagraphStyle("sn", fontName="Helvetica-Bold", fontSize=20,
                                         textColor=C_GOLD_H, alignment=TA_CENTER)),
               Paragraph(titre_sec, ParagraphStyle("st", fontName="Helvetica-Bold", fontSize=14,
                                                    textColor=C_WHITE_H, leading=20))]]
        ht = Table(hd, colWidths=[18 * mm, None])
        ht.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C_ACCENT),
                                 ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("LEFTPADDING", (0, 0), (0, 0), 6),
                                 ("LEFTPADDING", (1, 0), (1, 0), 10),
                                 ("TOPPADDING", (0, 0), (-1, -1), 10),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
        story.append(ht)
        story.append(Spacer(1, 12))
        for para in contenu.split("\n\n"):
            if not para.strip():
                continue
            for line in para.strip().split("\n"):
                line = line.strip()
                if not line:
                    continue
                if line.startswith("-"):
                    txt = line[1:].strip()
                    bt = (f"<b>{txt.split(' : ', 1)[0]}</b> : {txt.split(' : ', 1)[1]}"
                          if " : " in txt else txt)
                    story.append(Paragraph(f"◆  {bt}", bullet_style))
                elif line.endswith(":") and len(line) < 60:
                    story.append(Paragraph(line, ParagraphStyle("sub", fontName="Helvetica-Bold",
                                                                  fontSize=11, leading=16,
                                                                  textColor=C_ACCENT2,
                                                                  spaceBefore=10, spaceAfter=4)))
                else:
                    story.append(Paragraph(line, body_style))
            story.append(Spacer(1, 4))
    story.append(PageBreak())
    story.append(Spacer(1, 40))
    et = [[Paragraph("<b>ⵜⴰⵡⵓⵔⵉ — TAWURI</b><br/>Plateforme de l'Artisanat Marocain Authentique",
                     ParagraphStyle("end", fontName="Helvetica", fontSize=12, leading=20,
                                    textColor=C_ACCENT, alignment=TA_CENTER))]]
    etbl = Table(et, colWidths=[None])
    etbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C_ACCENT),
                               ("LEFTPADDING", (0, 0), (-1, -1), 20),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 20),
                               ("TOPPADDING", (0, 0), (-1, -1), 20),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 20)]))
    story.append(etbl)
    try:
        doc.build(story)
        return True
    except Exception as e:
        print(f"PDF error: {e}")
        return False

# ════════════════════════════════════════
# STATE GLOBAL
# ════════════════════════════════════════
class AppState:
    def __init__(self):
        self.current_user = None
        self.users = []
        self.artisans = []   # Aucun artisan SEED — uniquement inscrits
        self.rdvs = []
        self.evaluations = []
        self.creations = []
        self.articles = []
        self.messages = {}
        self.msg_count = 0
        self.statuts = {}
        self.guide_data = {k: dict(v) for k, v in GUIDE_DEFAULT.items()}
        self.guide_actif = True
        self._photo_cache = {}  # path -> PhotoImage

    def get_statut(self, email):
        return self.statuts.get(email, "Actif")

    def set_statut(self, email, statut):
        self.statuts[email] = statut

    def get_conversation_key(self, e1, e2):
        a, b = sorted([e1, e2])
        return f"{a}_{b}"

    def get_messages(self, e1, e2):
        return self.messages.get(self.get_conversation_key(e1, e2), [])

    def add_message(self, from_e, to_e, text, time_str):
        key = self.get_conversation_key(from_e, to_e)
        if key not in self.messages:
            self.messages[key] = []
        self.messages[key].append({"from": from_e, "text": text, "time": time_str})
        self.msg_count += 1

    def get_contacts_for_user(self, user_email):
        contacts = {}
        for key, msgs in self.messages.items():
            emails = key.split("_")
            if user_email in emails:
                other = emails[0] if emails[1] == user_email else emails[1]
                info = self._get_contact_info(other)
                if info:
                    contacts[other] = info
        if self.current_user and self.current_user.get("role") == "artisan":
            for r in self.rdvs:
                if r["artisanEmail"] == user_email:
                    contacts[r["etudiantEmail"]] = {
                        "nom": r["etudiant"], "email": r["etudiantEmail"], "avatar": "🧑‍🎓"
                    }
        else:
            for a in self.artisans:
                contacts[a["email"]] = {"nom": a["nom"], "email": a["email"], "avatar": a.get("avatar", "🏺")}
        return list(contacts.values())

    def _get_contact_info(self, email):
        for a in self.artisans:
            if a["email"] == email:
                return {"nom": a["nom"], "email": email, "avatar": a.get("avatar", "🏺")}
        for u in self.users:
            if u["email"] == email:
                return {"nom": u["nom"], "email": email, "avatar": u.get("avatar", "🧑‍🎓")}
        return {"nom": email.split("@")[0], "email": email, "avatar": "🧑‍🎓"}

    def get_artisan_by_email(self, email):
        return next((a for a in self.artisans if a["email"] == email), None)

    def is_logged_in(self): return self.current_user is not None
    def is_artisan(self): return self.is_logged_in() and self.current_user.get("role") == "artisan"
    def is_etudiant(self): return self.is_logged_in() and self.current_user.get("role") == "je"
    def is_admin(self): return self.is_logged_in() and self.current_user.get("role") == "admin"

    def my_rdvs(self):
        if not self.current_user: return []
        if self.is_artisan():
            return [r for r in self.rdvs if r["artisanEmail"] == self.current_user["email"] and r["status"] != "annulé"]
        return [r for r in self.rdvs if r["etudiantEmail"] == self.current_user["email"] and r["status"] != "annulé"]

    def my_articles(self):
        if not self.current_user: return []
        return [a for a in self.articles if a["artisan"] == self.current_user["email"]]

    def get_articles_for_artisan(self, email):
        return [a for a in self.articles if a["artisan"] == email]

    def my_evals_given(self):
        if not self.current_user: return []
        return [e for e in self.evaluations if e["etudiant"] == self.current_user["nom"]]

    def my_evals_received(self):
        if not self.current_user: return []
        return [e for e in self.evaluations if e["artisanEmail"] == self.current_user["email"]]

    def my_creations(self):
        if not self.current_user: return []
        return [c for c in self.creations if c["auteur"] == self.current_user["nom"]]

    def artisan_avg_note(self, email):
        evals = [e for e in self.evaluations if e["artisanEmail"] == email]
        if not evals: return None
        return sum(e["note"] for e in evals) / len(evals)

    def load_photo(self, path, size=(120, 120)):
        """Load and cache a photo thumbnail."""
        cache_key = f"{path}_{size[0]}x{size[1]}"
        if cache_key in self._photo_cache:
            return self._photo_cache[cache_key]
        try:
            img = Image.open(path)
            img.thumbnail(size, Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self._photo_cache[cache_key] = photo
            return photo
        except Exception:
            return None


state = AppState()


# ════════════════════════════════════════
# WIDGETS UTILITAIRES
# ════════════════════════════════════════
def make_frame(parent, bg=C_DARK, **kw): return tk.Frame(parent, bg=bg, **kw)
def make_label(parent, text="", fg=C_TEXT, bg=C_DARK, font=FONT_BODY, **kw):
    return tk.Label(parent, text=text, fg=fg, bg=bg, font=font, **kw)
def make_button(parent, text, command, bg=C_FOREST_L, fg=C_CREAM, font=FONT_BOLD,
                padx=16, pady=8, relief="flat", cursor="hand2", **kw):
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg, font=font,
                     padx=padx, pady=pady, relief=relief, cursor=cursor,
                     activebackground=C_SAGE, activeforeground=C_CREAM, bd=0, **kw)
def make_entry(parent, width=30, show=None, bg="#1e4433", fg=C_TEXT, font=FONT_BODY, insertbackground=C_CREAM):
    return tk.Entry(parent, width=width, show=show, bg=bg, fg=fg, font=font,
                    insertbackground=insertbackground, relief="flat",
                    highlightthickness=1, highlightcolor=C_SAGE, highlightbackground=C_BORDER)
def make_combobox(parent, values, width=28):
    style = ttk.Style(); style.theme_use("clam")
    style.configure("TCombobox", fieldbackground="#1e4433", background=C_FOREST_L,
                    foreground=C_TEXT, selectbackground=C_SAGE, selectforeground=C_CREAM, arrowcolor=C_GOLD)
    return ttk.Combobox(parent, values=values, width=width, state="readonly", font=FONT_BODY)
def make_text(parent, width=40, height=4):
    return tk.Text(parent, width=width, height=height, bg="#1e4433", fg=C_TEXT,
                   font=FONT_BODY, insertbackground=C_CREAM, relief="flat",
                   highlightthickness=1, highlightcolor=C_SAGE, highlightbackground=C_BORDER, wrap="word")
def separator(parent, bg=C_BORDER, pady=4):
    f = tk.Frame(parent, bg=bg, height=1); f.pack(fill="x", pady=pady); return f
def card_frame(parent, bg=C_FOREST, relief="flat", bd=1, **kw):
    return tk.Frame(parent, bg=bg, relief=relief, bd=bd,
                    highlightthickness=1, highlightbackground=C_BORDER, **kw)
def scrollable_frame(parent, bg=C_DARK):
    canvas = tk.Canvas(parent, bg=bg, highlightthickness=0)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)
    inner_id = canvas.create_window((0, 0), window=inner, anchor="nw")
    def on_cfg(e):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(inner_id, width=canvas.winfo_width())
    inner.bind("<Configure>", on_cfg)
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(inner_id, width=e.width))
    canvas.configure(yscrollcommand=scrollbar.set)
    def _mw(e):
        if e.delta: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        elif e.num == 4: canvas.yview_scroll(-1, "units")
        elif e.num == 5: canvas.yview_scroll(1, "units")
    canvas.bind_all("<MouseWheel>", _mw)
    canvas.bind_all("<Button-4>", _mw)
    canvas.bind_all("<Button-5>", _mw)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    return canvas, inner, scrollbar
def show_toast(root, message, duration=3000):
    toast = tk.Toplevel(root); toast.overrideredirect(True); toast.attributes("-topmost", True)
    root.update_idletasks()
    x = root.winfo_x() + root.winfo_width() - 370; y = root.winfo_y() + root.winfo_height() - 80
    toast.geometry(f"350x52+{x}+{y}"); toast.configure(bg=C_FOREST_M)
    tk.Label(toast, text=message, fg=C_CREAM, bg=C_FOREST_M, font=FONT_BODY, padx=16, pady=14, wraplength=320).pack(fill="both")
    toast.after(duration, toast.destroy)


# ════════════════════════════════════════
# DIALOGS
# ════════════════════════════════════════
class EvalDialog(tk.Toplevel):
    def __init__(self, parent, artisan_nom, artisan_email, on_submit):
        super().__init__(parent)
        self.title("Évaluer un artisan"); self.configure(bg=C_DARK)
        self.geometry("440x340"); self.resizable(False, False); self.grab_set()
        make_label(self, "Évaluer", fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(pady=(18, 2))
        make_label(self, artisan_nom, fg=C_CREAM, bg=C_DARK, font=FONT_BOLD).pack()
        make_label(self, "Note (1 à 5)", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(pady=(12, 2))
        self.note_var = tk.IntVar(value=4)
        star_row = make_frame(self, bg=C_DARK); star_row.pack()
        for i in range(1, 6):
            tk.Button(star_row, text=f"{i}★", bg=C_FOREST_M if i != 4 else C_GOLD, fg=C_CREAM, font=FONT_BODY,
                      relief="flat", padx=8, pady=5, cursor="hand2",
                      command=lambda v=i: self._set_note(v, star_row)).pack(side="left", padx=3)
        make_label(self, "Commentaire (optionnel)", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(pady=(10, 2))
        self.comment = make_text(self, width=44, height=3); self.comment.pack(padx=20)
        make_button(self, "Envoyer l'évaluation",
                    lambda: (on_submit(artisan_email, artisan_nom, self.note_var.get(),
                                       self.comment.get("1.0", "end").strip()), self.destroy()),
                    bg=C_FOREST_L).pack(pady=16)

    def _set_note(self, val, row):
        self.note_var.set(val)
        for i, btn in enumerate(row.winfo_children(), 1):
            btn.config(bg=C_GOLD if i <= val else C_FOREST_M)


class RDVDialog(tk.Toplevel):
    """Dialog to book a RDV with a specific artisan (no artisan selection)."""
    def __init__(self, parent, artisan, on_confirm):
        super().__init__(parent)
        self.title("Réserver un RDV"); self.configure(bg=C_DARK)
        self.geometry("460x340"); self.resizable(False, False); self.grab_set()
        make_label(self, "🗓 Réserver un rendez-vous", fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(pady=(18, 8))
        make_label(self, f"Artisan : {artisan.get('avatar', '🏺')} {artisan['nom']}", fg=C_CREAM, bg=C_DARK, font=FONT_BOLD).pack()
        make_label(self, f"Spécialité : {artisan.get('spec', '')}", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(pady=(2, 12))
        make_label(self, "Choisissez un créneau", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", padx=20)
        # Filter out taken creneaux for this artisan
        taken = [r["creneau"] for r in state.rdvs if r["artisanEmail"] == artisan["email"] and r["status"] != "annulé"]
        available = [c for c in CRENEAUX if c not in taken]
        self.cren_cb = make_combobox(self, available if available else ["Aucun créneau disponible"], width=40)
        self.cren_cb.pack(padx=20, pady=4, fill="x")
        make_label(self, "Note (optionnelle)", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", padx=20, pady=(8, 2))
        self.note = make_text(self, width=44, height=3); self.note.pack(padx=20)
        make_button(self, "✅ Confirmer la réservation", lambda: self._confirm(on_confirm, artisan), bg=C_FOREST_L).pack(pady=16)

    def _confirm(self, on_confirm, artisan):
        cren = self.cren_cb.get()
        if not cren or cren == "Aucun créneau disponible":
            show_toast(self.master, "⚠️ Aucun créneau disponible"); return
        on_confirm(artisan, cren); self.destroy()


class ArtisanProfileDialog(tk.Toplevel):
    """Full artisan profile with photo catalogue + RDV booking."""
    def __init__(self, parent, app, artisan):
        super().__init__(parent)
        self.title(f"Profil — {artisan['nom']}"); self.configure(bg=C_DARK)
        self.geometry("760x680"); self.grab_set()
        self.app = app
        self.artisan = artisan

        # Header
        header = make_frame(self, bg=C_FOREST); header.pack(fill="x")
        h_row = make_frame(header, bg=C_FOREST); h_row.pack(fill="x", padx=24, pady=16)
        av = make_frame(h_row, bg=C_FOREST_M, width=72, height=72); av.pack(side="left", padx=(0, 16))
        av.pack_propagate(False)
        make_label(av, artisan.get("avatar", "🏺"), fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
        info = make_frame(h_row, bg=C_FOREST); info.pack(side="left", fill="x", expand=True)
        make_label(info, artisan["nom"], fg=C_CREAM, bg=C_FOREST, font=FONT_BIG).pack(anchor="w")
        make_label(info, artisan.get("spec", ""), fg=C_MINT, bg=C_FOREST, font=FONT_BODY).pack(anchor="w")
        make_label(info, f"📍 {artisan.get('ville', '')}", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
        avg = state.artisan_avg_note(artisan["email"])
        if avg:
            stars = "★" * round(avg) + "☆" * (5 - round(avg))
            make_label(info, f"{stars} {avg:.1f}/5", fg=C_GOLD, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
        if artisan.get("bio"):
            make_label(info, artisan["bio"], fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL, wraplength=420).pack(anchor="w", pady=4)
        make_label(h_row, f"À partir de\n{artisan.get('prix', 0)} DH", fg=C_GOLD, bg=C_FOREST, font=FONT_BOLD).pack(side="right")

        separator(self, pady=0)

        # Catalogue section
        make_label(self, "🏺 Catalogue de l'artisan", fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(anchor="w", padx=24, pady=(12, 4))

        cat_frame = make_frame(self, bg=C_DARK); cat_frame.pack(fill="x", padx=24, expand=True)
        _, cat_inner, _ = scrollable_frame(cat_frame, bg=C_DARK)

        articles = state.get_articles_for_artisan(artisan["email"])
        if not articles:
            make_label(cat_inner, "Aucun article dans le catalogue.", fg=C_MUTED, bg=C_DARK, font=FONT_BODY).pack(pady=20)
        else:
            grid = make_frame(cat_inner, bg=C_DARK); grid.pack(fill="x", pady=8)
            for idx, art in enumerate(articles):
                col = idx % 3; grid.grid_columnconfigure(col, weight=1)
                c = card_frame(grid, bg=C_FOREST)
                c.grid(row=idx // 3, column=col, padx=6, pady=6, sticky="nsew")
                # Photo
                img_frame = make_frame(c, bg=C_FOREST_M, width=100, height=90); img_frame.pack(fill="x"); img_frame.pack_propagate(False)
                if art.get("photo_path") and os.path.exists(art["photo_path"]):
                    photo = state.load_photo(art["photo_path"], (100, 90))
                    if photo:
                        lbl = tk.Label(img_frame, image=photo, bg=C_FOREST_M)
                        lbl.image = photo; lbl.pack(expand=True)
                    else:
                        make_label(img_frame, art.get("emoji", "🏺"), fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
                else:
                    make_label(img_frame, art.get("emoji", "🏺"), fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
                body = make_frame(c, bg=C_FOREST); body.pack(fill="x", padx=8, pady=6)
                make_label(body, art["nom"], fg=C_CREAM, bg=C_FOREST, font=FONT_BOLD).pack(anchor="w")
                if art.get("desc"):
                    make_label(body, art["desc"][:60] + ("..." if len(art.get("desc", "")) > 60 else ""),
                               fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL, wraplength=140).pack(anchor="w")

        separator(self, pady=4)

        # RDV section at bottom
        rdv_frame = make_frame(self, bg=C_FOREST_M); rdv_frame.pack(fill="x", padx=24, pady=(4, 20))
        make_label(rdv_frame, "📅 Prendre un rendez-vous avec cet artisan", fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(anchor="w", padx=16, pady=(12, 4))
        btn_row = make_frame(rdv_frame, bg=C_FOREST_M); btn_row.pack(fill="x", padx=16, pady=(0, 12))
        make_button(btn_row, "🗓 Réserver un créneau", lambda: self._book_rdv(), bg=C_FOREST_L, pady=10).pack(side="left", padx=(0, 12))
        if state.is_etudiant():
            make_button(btn_row, "💬 Envoyer un message", lambda: self._open_msg(), bg=C_FOREST, pady=10).pack(side="left")

    def _book_rdv(self):
        if not state.is_etudiant():
            show_toast(self, "🔒 Connectez-vous en tant qu'étudiant"); return
        def on_confirm(artisan, cren):
            u = state.current_user
            rdv = {"id": len(state.rdvs) + 1, "etudiant": u["nom"], "etudiantEmail": u["email"],
                   "artisan": artisan["nom"], "artisanEmail": artisan["email"],
                   "artisanAvatar": artisan.get("avatar", "🏺"), "creneau": cren, "status": "en attente"}
            state.rdvs.append(rdv)
            show_toast(self.app, f"✅ RDV confirmé avec {artisan['nom']} — {cren}")
        RDVDialog(self, self.artisan, on_confirm)

    def _open_msg(self):
        self.destroy()
        self.app._show_page("msg")


class ArticleDialog(tk.Toplevel):
    """Article dialog with photo upload (no price field)."""
    def __init__(self, parent, on_save, article=None):
        super().__init__(parent)
        self.title("Article"); self.configure(bg=C_DARK)
        self.geometry("480x480"); self.resizable(False, False); self.grab_set()
        self.photo_path = article.get("photo_path", "") if article else ""
        self._photo_ref = None

        make_label(self, "Ajouter un article" if not article else "Modifier l'article",
                   fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(pady=(18, 8))
        form = make_frame(self, bg=C_DARK); form.pack(padx=20, fill="x")
        self.fields = {}
        for lbl, key in [("Nom de l'article", "nom")]:
            make_label(form, lbl, fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            e = make_entry(form, width=44); e.pack(fill="x", ipady=4)
            if article and key in article: e.insert(0, str(article[key]))
            self.fields[key] = e
        make_label(form, "Description", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
        self.desc = make_text(form, width=44, height=3); self.desc.pack()
        if article and "desc" in article: self.desc.insert("1.0", article["desc"])

        # Photo upload
        make_label(form, "📷 Photo de l'article", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", pady=(10, 2))
        photo_row = make_frame(form, bg=C_DARK); photo_row.pack(fill="x")
        self.photo_label = make_label(photo_row, "Aucune photo sélectionnée", fg=C_MUTED, bg=C_DARK, font=FONT_SMALL)
        self.photo_label.pack(side="left", padx=(0, 8))
        make_button(photo_row, "📂 Choisir une photo", self._pick_photo, bg=C_FOREST_M, padx=10, pady=5).pack(side="left")
        self.preview_frame = make_frame(form, bg=C_DARK, height=80); self.preview_frame.pack(fill="x", pady=4)
        if self.photo_path and os.path.exists(self.photo_path):
            self._show_preview(self.photo_path)
            self.photo_label.config(text=os.path.basename(self.photo_path))

        make_button(self, "💾 Enregistrer", lambda: self._save(on_save), bg=C_FOREST_L).pack(pady=16)

    def _pick_photo(self):
        path = filedialog.askopenfilename(
            title="Choisir une photo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"), ("Tous les fichiers", "*.*")]
        )
        if path:
            self.photo_path = path
            self.photo_label.config(text=os.path.basename(path))
            self._show_preview(path)

    def _show_preview(self, path):
        for w in self.preview_frame.winfo_children(): w.destroy()
        photo = state.load_photo(path, (80, 70))
        if photo:
            self._photo_ref = photo
            lbl = tk.Label(self.preview_frame, image=photo, bg=C_DARK)
            lbl.image = photo; lbl.pack(side="left")

    def _save(self, on_save):
        nom = self.fields["nom"].get().strip()
        desc = self.desc.get("1.0", "end").strip()
        if not nom:
            show_toast(self.master, "⚠️ Nom requis"); return
        on_save(nom, desc, self.photo_path); self.destroy()


class GuideManagerDialog(tk.Toplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.title("🎨 Gérer le Guide TAWURI")
        self.configure(bg=C_DARK); self.geometry("780x620"); self.grab_set()
        self.app = app
        make_label(self, "🎨 Gestion du Guide Artisanal", fg=C_GOLD, bg=C_DARK, font=FONT_TITLE).pack(pady=(18, 4))
        btn_row = make_frame(self, bg=C_DARK); btn_row.pack(pady=(0, 12))
        make_button(btn_row, "✏️ Modifier un artisanat", self._modifier_guide, bg=C_FOREST_L, padx=14, pady=8).pack(side="left", padx=6)
        make_button(btn_row, "🗑 Supprimer le guide", self._supprimer_guide, bg="#3a1a1a", fg=C_RED, padx=14, pady=8).pack(side="left", padx=6)
        # Bouton Restaurer supprimé
        separator(self, pady=4)
        status_txt = "✅ Guide actif" if state.guide_actif else "❌ Guide supprimé"
        status_col = C_MINT if state.guide_actif else C_RED
        make_label(self, status_txt, fg=status_col, bg=C_DARK, font=FONT_BOLD).pack(pady=4)
        preview_frame = card_frame(self, bg=C_FOREST); preview_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        _, inner, _ = scrollable_frame(preview_frame, bg=C_FOREST)
        for key, gdata in state.guide_data.items():
            row = make_frame(inner, bg=C_FOREST_M); row.pack(fill="x", padx=12, pady=4)
            col = gdata.get("couleur", "#1a3a2a")
            tk.Label(row, text=gdata.get("emoji", "◆"), bg=col, fg="white",
                     font=("Helvetica", 20), padx=8, pady=6).pack(side="left")
            info = make_frame(row, bg=C_FOREST_M); info.pack(side="left", padx=12, pady=8, fill="x", expand=True)
            make_label(info, gdata.get("nom", ""), fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(anchor="w")
            k = key
            make_button(row, "✏️", lambda k=k: self._edit_artisanat(k), bg=C_FOREST_L, padx=8, pady=4).pack(side="right", padx=8)

    def _modifier_guide(self):
        keys = list(state.guide_data.keys())
        win = tk.Toplevel(self); win.title("Choisir un artisanat"); win.configure(bg=C_DARK)
        win.geometry("360x300"); win.grab_set()
        make_label(win, "Quel artisanat modifier ?", fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(pady=(18, 12))
        for k in keys:
            gdata = state.guide_data[k]
            make_button(win, f"{gdata.get('emoji', '')}  {gdata.get('nom', k)}",
                        lambda k=k, w=win: (win.destroy(), self._edit_artisanat(k)),
                        bg=C_FOREST_L, pady=8).pack(fill="x", padx=30, pady=3)

    def _edit_artisanat(self, key):
        gdata = state.guide_data.get(key, {})
        win = tk.Toplevel(self); win.title(f"Modifier — {gdata.get('nom', key)}")
        win.configure(bg=C_DARK); win.geometry("680x560"); win.grab_set()
        make_label(win, f"✏️ Modifier : {gdata.get('nom', key)}", fg=C_GOLD, bg=C_DARK, font=FONT_SUB).pack(pady=(16, 8))
        _, inner, _ = scrollable_frame(win, bg=C_DARK)
        fields = {}
        champs = [
            ("histoire", "📜 Histoire"),
            ("histoire_suite", "📖 Histoire (suite)"),
            ("techniques", "🔧 Techniques & matières"),
            ("symbolisme", "🔮 Symbolisme & décors"),
            ("conservation", "🛡️ Conservation & entretien")
        ]
        for field, label in champs:
            make_label(inner, label, fg=C_MINT, bg=C_DARK, font=FONT_BOLD).pack(anchor="w", padx=20, pady=(8, 2))
            # Augmenter la hauteur du Text pour les longs contenus
            t = tk.Text(inner, width=70, height=8, bg="#1e4433", fg=C_TEXT, font=("Helvetica", 10),
                        insertbackground=C_CREAM, relief="flat", wrap="word")
            t.pack(padx=20, pady=(0, 4))
            t.insert("1.0", gdata.get(field, ""))
            fields[field] = t

        def sauvegarder():
            for field_name, text_widget in fields.items():
                gdata[field_name] = text_widget.get("1.0", "end").strip()
            state.guide_data[key] = gdata
            show_toast(self.app, f"✅ Artisanat '{gdata.get('nom', key)}' modifié !")
            win.destroy()
        make_button(win, "💾 Sauvegarder", sauvegarder, bg=C_FOREST_L, pady=10).pack(pady=12)

    def _supprimer_guide(self):
        if messagebox.askyesno("Supprimer le guide", "Êtes-vous sûr ?", parent=self):
            state.guide_actif = False
            show_toast(self.app, "🗑 Guide supprimé.")
            self.destroy()


# ════════════════════════════════════════
# APPLICATION PRINCIPALE
# ════════════════════════════════════════
class TawuriApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ⵜⴰⵡⵓⵔⵉ — TAWURI | Artisanat Marocain")
        self.geometry("1200x780"); self.configure(bg=C_DARK); self.minsize(900, 600)
        self._anim_angle = 0
        self._seed_artisans()   # Ajout des comptes seed artisan
        self._show_auth_screen()

    def _seed_artisans(self):
        """Ajoute les 4 artisans seed fournis par l'utilisateur."""
        seed_data = [
            {"nom": "Aberghou Fouad", "tel": "0654111329", "pwd": "aberghou1", "spec": "Maroquinerie", "bio": "Artiste peintre sur tissu", "instagram": "fouad_kech", "adresse": "quartier ALQANNARIA, Marrakech", "avatar": "🎨", "ville": "Marrakech", "prix": 150},
            {"nom": "Khalid Benmina", "tel": "0661745988", "pwd": "benmina2", "spec": "Tissage", "bio": "L’artisanat marocain du cuivre", "adresse": "Sidi Youssef, Souk Rbiâa", "avatar": "🪡", "ville": "Marrakech", "prix": 120},
            {"nom": "Ibrahim", "tel": "0633510672", "pwd": "ibrahim3", "spec": "Tissage", "bio": "Vannerie", "instagram": "shopdeco_n4", "adresse": "Derb Dabachi, Marrakech", "avatar": "🪡", "ville": "Marrakech", "prix": 130},
            {"nom": "El liouami Ahmed", "tel": "0662778347", "pwd": "liouami4", "spec": "Tissage", "adresse": "218 Riad Zitoune en face du province Medina Marrakech", "avatar": "🪡", "ville": "Marrakech", "prix": 140}
        ]
        for a in seed_data:
            # Vérifier si déjà présent (par téléphone)
            if any(art.get("tel") == a["tel"] for art in state.artisans):
                continue
            artisan_dict = {
                "nom": a["nom"],
                "email": a["tel"],  # on utilise le téléphone comme identifiant unique
                "tel": a["tel"],
                "ville": a["ville"],
                "role": "artisan",
                "spec": a["spec"],
                "bio": a.get("bio", ""),
                "prix": a["prix"],
                "avatar": a["avatar"],
                "pwd": a["pwd"],   # stocké pour la connexion
                "instagram": a.get("instagram", ""),
                "adresse": a.get("adresse", "")
            }
            state.artisans.append(artisan_dict)
            state.users.append(artisan_dict.copy())

    # ══════════════════════════════════════
    # ÉCRAN D'AUTHENTIFICATION
    # ══════════════════════════════════════
    def _show_auth_screen(self):
        for w in self.winfo_children(): w.destroy()
        outer = make_frame(self, bg=C_DARK); outer.pack(fill="both", expand=True)

        left = make_frame(outer, bg=C_FOREST, width=420); left.pack(side="left", fill="y"); left.pack_propagate(False)
        make_label(left, "ⵜⴰⵡⵓⵔⵉ", fg=C_GOLD, bg=C_FOREST, font=("Georgia", 36, "bold")).pack(pady=(80, 4))
        make_label(left, "TAWURI", fg=C_CREAM, bg=C_FOREST, font=("Georgia", 18)).pack()
        separator(left, bg=C_GOLD, pady=16)
        make_label(left, "Artisanat Marocain Authentique", fg=C_MINT, bg=C_FOREST, font=FONT_BODY).pack(pady=4)
        make_label(left, "« Chaque geste est un héritage,\nchaque création est une âme. »",
                   fg=C_MUTED, bg=C_FOREST, font=("Helvetica", 11, "italic"), justify="center").pack(pady=20)

        arts_data = [("🏺", "Poterie"), ("🪡", "Tissage"), ("🪙", "Bijouterie"),
                     ("🪵", "Bois sculpté"), ("🎨", "Maroquinerie"), ("🪔", "Zellige")]
        grid = make_frame(left, bg=C_FOREST); grid.pack(pady=16)
        for i, (em, nm) in enumerate(arts_data):
            c = card_frame(grid, bg=C_FOREST_M)
            c.grid(row=i // 3, column=i % 3, padx=5, pady=5, sticky="nsew")
            make_label(c, em, fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 22)).pack(pady=(8, 2))
            make_label(c, nm, fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(pady=(0, 8))

        # Admin quick access
        sep2 = tk.Frame(left, bg=C_GOLD, height=1); sep2.pack(fill="x", padx=20, pady=(16, 8))
        make_label(left, "🔒 Accès Admin", fg=C_GOLD, bg=C_FOREST, font=FONT_SMALL).pack()
        demo_row = make_frame(left, bg=C_FOREST); demo_row.pack(pady=8)

        def demo_login_admin():
            code = simpledialog.askstring("🔒 Accès Admin", "Code administrateur :", show="•", parent=self)
            if code == "4444":
                state.current_user = {"nom": "Admin TAWURI", "email": "admin@tawuri.ma", "tel": "", "ville": "Rabat",
                                      "role": "admin", "spec": "", "bio": "", "prix": 0, "avatar": "🔒"}
                show_toast(self, "🔓 Accès Admin accordé"); self.after(400, self._launch_main_app)
            elif code is not None:
                messagebox.showerror("Accès refusé", "Code incorrect. Code admin : 4444")

        tk.Button(demo_row, text="🔒 Admin", command=demo_login_admin, bg="#3a1a1a", fg=C_RED,
                  font=FONT_SMALL, relief="flat", cursor="hand2", padx=14, pady=7, bd=0).pack()

        # Right column — forms
        right_canvas, right_inner, _ = scrollable_frame(outer, bg=C_DARK)
        make_label(right_inner, "Rejoindre TAWURI", fg=C_CREAM, bg=C_DARK, font=FONT_TITLE).pack(pady=(30, 4), padx=40, anchor="w")

        # Onglets principaux : Inscription / Connexion
        tab_frame = make_frame(right_inner, bg=C_DARK); tab_frame.pack(padx=40, anchor="w", pady=(0, 16))
        tab_panels = {}

        def switch_auth_tab(t):
            for tid, (btn, panel) in tab_panels.items():
                btn.config(bg=C_FOREST_L if tid == t else C_FOREST, fg=C_CREAM if tid == t else C_MUTED)
                if tid == t: panel.pack(fill="x", padx=40, pady=(0, 20))
                else: panel.pack_forget()
                self.switch_auth_tab = switch_auth_tab

        # Onglet Inscription
        btn_insc = tk.Button(tab_frame, text="S'inscrire", bg=C_FOREST_L, fg=C_CREAM, font=FONT_BODY,
                             relief="flat", cursor="hand2", padx=20, pady=8, bd=0,
                             command=lambda: switch_auth_tab("inscription"))
        btn_insc.pack(side="left", padx=2)
        insc_panel = make_frame(right_inner, bg=C_DARK)
        tab_panels["inscription"] = (btn_insc, insc_panel)
        self._build_inscription_form(insc_panel)

        # Onglet Connexion - dorénavant deux sous-onglets (Étudiant / Artisan)
        btn_conn = tk.Button(tab_frame, text="Se connecter", bg=C_FOREST, fg=C_MUTED, font=FONT_BODY,
                             relief="flat", cursor="hand2", padx=20, pady=8, bd=0,
                             command=lambda: switch_auth_tab("connexion"))
        btn_conn.pack(side="left", padx=2)
        conn_panel = make_frame(right_inner, bg=C_DARK)
        tab_panels["connexion"] = (btn_conn, conn_panel)
        self._build_connexion_form(conn_panel)

        switch_auth_tab("inscription")

    def _build_inscription_form(self, parent):
        """Formulaire d'inscription avec ordre précis des champs selon le rôle."""
        # Variables
        self.role_var = tk.StringVar(value="je")  # "je" = étudiant, "art" = artisan

        # Card principal
        card = card_frame(parent, bg=C_FOREST); card.pack(fill="x", pady=(0, 8))

        # Sélection du rôle (boutons Étudiant / Artisan)
        role_row = make_frame(card, bg=C_FOREST); role_row.pack(padx=20, pady=(14, 8), fill="x")
        self.btn_role_etu = tk.Button(role_row, text="🧑‍🎓 Étudiant", bg=C_GOLD, fg=C_DARK, font=FONT_BOLD,
                                      relief="flat", cursor="hand2", padx=20, pady=8,
                                      command=lambda: self._select_role_inscription("je"))
        self.btn_role_etu.pack(side="left", padx=(0, 8))
        self.btn_role_art = tk.Button(role_row, text="🏺 Artisan", bg=C_FOREST_M, fg=C_MUTED, font=FONT_BOLD,
                                      relief="flat", cursor="hand2", padx=20, pady=8,
                                      command=lambda: self._select_role_inscription("art"))
        self.btn_role_art.pack(side="left")

        # Conteneur dynamique pour les champs (on va le construire et le détruire à chaque changement de rôle)
        self.fields_container = make_frame(card, bg=C_FOREST)
        self.fields_container.pack(padx=20, pady=(0, 8), fill="x")
        self._refresh_inscription_fields()

        # Bouton de création (placé en bas)
        btn_card = card_frame(parent, bg=C_FOREST_M); btn_card.pack(fill="x", pady=(0, 4))
        make_button(btn_card, "✅ Créer mon compte gratuitement", self._handle_inscription, bg=C_FOREST_L, pady=12).pack(fill="x", padx=20, pady=14)
        make_label(btn_card, "L'inscription est entièrement gratuite.", fg=C_MINT, bg=C_FOREST_M, font=FONT_SMALL).pack(pady=(0, 12))

        # Lien vers connexion
        tk.Button(parent, text="Déjà inscrit ? Se connecter →", bg=C_DARK, fg=C_GOLD,
                  font=FONT_SMALL, relief="flat", cursor="hand2",
                  command=lambda: self._switch_to_conn_tab()).pack(pady=4)

    def _refresh_inscription_fields(self):
        """Reconstruit les widgets du formulaire d'inscription dans l'ordre souhaité."""
        for w in self.fields_container.winfo_children():
            w.destroy()

        role = self.role_var.get()
        self.reg_fields = {}  # stockage des Entry/Text
        self.reg_ville = None

        if role == "je":
            # Étudiant : Nom complet → Email académique → Mot de passe → Ville
            # Nom complet
            make_label(self.fields_container, "Nom complet *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["nom"] = make_entry(self.fields_container, width=50)
            self.reg_fields["nom"].pack(fill="x", ipady=5)

            # Email académique
            make_label(self.fields_container, "Email académique * (@uca.ac.ma)", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["email"] = make_entry(self.fields_container, width=50)
            self.reg_fields["email"].pack(fill="x", ipady=5)

            # Mot de passe
            make_label(self.fields_container, "Mot de passe *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["pwd"] = make_entry(self.fields_container, width=50, show="•")
            self.reg_fields["pwd"].pack(fill="x", ipady=5)

            # Ville
            make_label(self.fields_container, "Ville *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_ville = make_combobox(self.fields_container, VILLES, width=48)
            self.reg_ville.pack(fill="x", ipady=2)

        else:
            # Artisan : Nom complet → Téléphone → Mot de passe → Spécialité → Description → Prix de la séance
            # Nom complet
            make_label(self.fields_container, "Nom complet *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["nom"] = make_entry(self.fields_container, width=50)
            self.reg_fields["nom"].pack(fill="x", ipady=5)

            # Téléphone
            make_label(self.fields_container, "Téléphone (numéro) *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["tel"] = make_entry(self.fields_container, width=50)
            self.reg_fields["tel"].pack(fill="x", ipady=5)

            # Mot de passe
            make_label(self.fields_container, "Mot de passe *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_fields["pwd"] = make_entry(self.fields_container, width=50, show="•")
            self.reg_fields["pwd"].pack(fill="x", ipady=5)

            # Spécialité
            make_label(self.fields_container, "Spécialité artisanale *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_spec = make_combobox(self.fields_container, SPECIALITES, width=48)
            self.reg_spec.pack(fill="x", ipady=2)

            # Description de l'atelier
            make_label(self.fields_container, "Description de l'atelier", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_bio = make_text(self.fields_container, width=50, height=3)
            self.reg_bio.pack()

            # Prix de la séance
            make_label(self.fields_container, "Prix de la séance (DH) *", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
            self.reg_prix = make_entry(self.fields_container, width=50)
            self.reg_prix.pack(fill="x", ipady=5)

        # Pour l'étudiant, on a aussi besoin d'un champ ville déjà traité ; on garde la référence pour uniformité
        if role == "je":
            self.reg_spec = None
            self.reg_bio = None
            self.reg_prix = None

    def _select_role_inscription(self, role):
        self.role_var.set(role)
        if role == "je":
            self.btn_role_etu.config(bg=C_GOLD, fg=C_DARK)
            self.btn_role_art.config(bg=C_FOREST_M, fg=C_MUTED)
        else:
            self.btn_role_art.config(bg=C_GOLD, fg=C_DARK)
            self.btn_role_etu.config(bg=C_FOREST_M, fg=C_MUTED)
        self._refresh_inscription_fields()

    def _switch_to_conn_tab(self):
        if hasattr(self, 'switch_auth_tab'):
            self.switch_auth_tab("connexion")
        else:
            # Fallback: recherche du bouton "Se connecter" dans la barre d'onglets
            for child in self.winfo_children():
                if isinstance(child, tk.Frame):
                    for sub in child.winfo_children():
                        if isinstance(sub, tk.Frame) and sub.winfo_children():
                            for btn in sub.winfo_children():
                                if isinstance(btn, tk.Button) and btn.cget("text") == "Se connecter":
                                    btn.invoke()
                                    return

    def _handle_inscription(self):
        role = self.role_var.get()
        nom = self.reg_fields["nom"].get().strip()
        pwd = self.reg_fields["pwd"].get()
        if not nom or not pwd:
            messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs obligatoires.")
            return

        if role == "je":
            email = self.reg_fields["email"].get().strip()
            ville = self.reg_ville.get() if self.reg_ville else ""
            if not email or not ville:
                messagebox.showwarning("Champs manquants", "Email et ville requis.")
                return
            if not is_academic_account(email):
                messagebox.showerror("Email invalide", "❌ Seuls les comptes académiques @uca.ac.ma sont autorisés pour les étudiants.")
                return
            existing = [u["email"] for u in state.users] + [a["email"] for a in state.artisans]
            if email in existing:
                messagebox.showwarning("Email utilisé", "Cet email est déjà enregistré.")
                return
            user = {"nom": nom, "email": email, "tel": "", "ville": ville,
                    "role": "je", "spec": "", "bio": "", "prix": 0, "avatar": "🧑‍🎓", "pwd": pwd}
            state.users.append(user)
            state.current_user = user
            show_toast(self, f"✅ Compte étudiant créé ! Bienvenue, {nom} !")
            self.after(600, self._launch_main_app)
        else:
            tel = self.reg_fields["tel"].get().strip()
            if not tel or not tel.isdigit() or len(tel) < 9:
                messagebox.showerror("Téléphone invalide", "Le numéro de téléphone doit contenir au moins 9 chiffres.")
                return
            spec = self.reg_spec.get() if self.reg_spec else ""
            if not spec:
                messagebox.showwarning("Spécialité requise", "Veuillez sélectionner une spécialité.")
                return
            bio = self.reg_bio.get("1.0", "end").strip() if self.reg_bio else ""
            prix_str = self.reg_prix.get().strip() if self.reg_prix else ""
            try:
                prix = int(prix_str) if prix_str else 150
            except:
                prix = 150
            existing = [a["email"] for a in state.artisans] + [u.get("email") for u in state.users if u.get("email")]
            if tel in existing:
                messagebox.showwarning("Téléphone utilisé", "Ce numéro est déjà enregistré.")
                return
            avatar = spec.split(" ")[0] if spec else "🏺"
            user = {"nom": nom, "email": tel, "tel": tel, "ville": "Marrakech", "role": "artisan",
                    "spec": spec, "bio": bio, "prix": prix, "avatar": avatar, "pwd": pwd}
            state.artisans.append(user)
            state.users.append(user)
            state.current_user = user
            show_toast(self, f"✅ Compte artisan créé ! Bienvenue, {nom} !")
            self.after(600, self._launch_main_app)

    def _build_connexion_form(self, parent):
        """Deux onglets distincts : Étudiant et Artisan."""
        # Style des onglets
        tabs_frame = make_frame(parent, bg=C_DARK)
        tabs_frame.pack(fill="x", pady=(0, 12))

        # Variables pour stocker les widgets de chaque onglet
        self.conn_panels = {}
        self.conn_fields = {}

        def switch_conn_tab(tab_id):
            for tid, panel in self.conn_panels.items():
                if tid == tab_id:
                    panel.pack(fill="x", expand=True)
                else:
                    panel.pack_forget()
            # Mise à jour style des boutons
            for tid, btn in self.conn_buttons.items():
                btn.config(bg=C_GOLD if tid == tab_id else C_FOREST, fg=C_DARK if tid == tab_id else C_MUTED)

        # Boutons onglets
        self.conn_buttons = {}
        btn_etu = tk.Button(tabs_frame, text="🧑‍🎓 Étudiant", command=lambda: switch_conn_tab("etudiant"),
                            bg=C_GOLD, fg=C_DARK, font=FONT_BODY, relief="flat", padx=20, pady=8)
        btn_etu.pack(side="left", padx=2)
        self.conn_buttons["etudiant"] = btn_etu

        btn_art = tk.Button(tabs_frame, text="🏺 Artisan", command=lambda: switch_conn_tab("artisan"),
                            bg=C_FOREST, fg=C_MUTED, font=FONT_BODY, relief="flat", padx=20, pady=8)
        btn_art.pack(side="left", padx=2)
        self.conn_buttons["artisan"] = btn_art

        # Panels
        panel_etu = card_frame(parent, bg=C_FOREST)
        make_label(panel_etu, "Connexion étudiant", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 8))
        form_etu = make_frame(panel_etu, bg=C_FOREST); form_etu.pack(padx=20, fill="x", pady=(0, 16))
        make_label(form_etu, "Email académique", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
        self.conn_fields["etu_email"] = make_entry(form_etu, width=50)
        self.conn_fields["etu_email"].pack(fill="x", ipady=5)
        make_label(form_etu, "Mot de passe", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
        self.conn_fields["etu_pwd"] = make_entry(form_etu, width=50, show="•")
        self.conn_fields["etu_pwd"].pack(fill="x", ipady=5)
        make_button(panel_etu, "🔓 Se connecter", lambda: self._handle_connexion("etudiant"), bg=C_FOREST_L, pady=12).pack(fill="x", padx=20, pady=(4, 16))

        panel_art = card_frame(parent, bg=C_FOREST)
        make_label(panel_art, "Connexion artisan", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 8))
        form_art = make_frame(panel_art, bg=C_FOREST); form_art.pack(padx=20, fill="x", pady=(0, 16))
        make_label(form_art, "Téléphone", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
        self.conn_fields["art_tel"] = make_entry(form_art, width=50)
        self.conn_fields["art_tel"].pack(fill="x", ipady=5)
        make_label(form_art, "Mot de passe", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(6, 1))
        self.conn_fields["art_pwd"] = make_entry(form_art, width=50, show="•")
        self.conn_fields["art_pwd"].pack(fill="x", ipady=5)
        make_button(panel_art, "🔓 Se connecter", lambda: self._handle_connexion("artisan"), bg=C_FOREST_L, pady=12).pack(fill="x", padx=20, pady=(4, 16))

        self.conn_panels["etudiant"] = panel_etu
        self.conn_panels["artisan"] = panel_art
        switch_conn_tab("etudiant")

    def _handle_connexion(self, role):
        if role == "etudiant":
            login = self.conn_fields["etu_email"].get().strip()
            pwd = self.conn_fields["etu_pwd"].get()
            # Admin bypass
            if login == "admin@tawuri.ma" and pwd == "4444":
                state.current_user = {"nom": "Admin TAWURI", "email": "admin@tawuri.ma", "tel": "", "ville": "Rabat",
                                      "role": "admin", "spec": "", "bio": "", "prix": 0, "avatar": "🔒"}
                show_toast(self, "🔓 Accès Admin accordé"); self.after(400, self._launch_main_app); return
            # Chercher étudiant
            found = None
            for u in state.users:
                if u.get("email") == login and u.get("role") == "je" and u.get("pwd") == pwd:
                    found = u
                    break
            if not found:
                messagebox.showerror("Connexion échouée", "Email ou mot de passe incorrect.")
                return
        else:  # artisan
            login = self.conn_fields["art_tel"].get().strip()
            pwd = self.conn_fields["art_pwd"].get()
            found = None
            for a in state.artisans:
                if a.get("email") == login and a.get("pwd") == pwd:
                    found = a
                    break
            if not found:
                messagebox.showerror("Connexion échouée", "Téléphone ou mot de passe incorrect.")
                return

        state.current_user = found
        statut = state.get_statut(found["email"])
        if statut in ("Restreint", "Bloqué"):
            show_toast(self, f"⚠️ Connexion avec compte {statut.lower()}.")
            self.after(400, lambda: self._launch_main_app(restricted=True))
        else:
            show_toast(self, f"✅ Bonjour, {found['nom']} !")
            self.after(400, self._launch_main_app)

    def _launch_main_app(self, restricted=False):
        for w in self.winfo_children(): w.destroy()
        if restricted:
            self._page_restriction(); return
        self._build_nav(); self._build_main()
        pid = "admin" if state.is_admin() else "accueil"
        self._show_page(pid)

    def _page_restriction(self):
        outer = make_frame(self, bg=C_DARK); outer.pack(fill="both", expand=True)
        center = make_frame(outer, bg=C_DARK); center.pack(expand=True)
        card = card_frame(center, bg="#3a1a1a"); card.pack(padx=60, pady=40)
        make_label(card, "⚠️", fg=C_RED, bg="#3a1a1a", font=("Helvetica", 64)).pack(pady=(30, 8))
        make_label(card, "Accès Restreint", fg=C_RED, bg="#3a1a1a", font=FONT_TITLE).pack()
        u = state.current_user; statut = state.get_statut(u["email"])
        make_label(card, f"Votre compte ({u['email']}) a été {statut.lower()} par l'administrateur.",
                   fg=C_CREAM, bg="#3a1a1a", font=FONT_BODY).pack(pady=8, padx=30)
        make_label(card, "Veuillez contacter l'administrateur TAWURI pour réactiver votre accès.",
                   fg=C_MUTED, bg="#3a1a1a", font=FONT_BODY).pack(pady=4, padx=30)
        make_label(card, "📧 admin@tawuri.ma  |  Instagram : @tawu.ri",
                   fg=C_GOLD, bg="#3a1a1a", font=FONT_SMALL).pack(pady=8)
        make_button(card, "← Retour à l'accueil", self._deconnecter, bg=C_FOREST_M, pady=10).pack(pady=(16, 30))

    # ══════════════════════════════════════
    # NAVIGATION
    # ══════════════════════════════════════
    def _build_nav(self):
        self.nav = make_frame(self, bg=C_FOREST, height=60)
        self.nav.pack(fill="x", side="top"); self.nav.pack_propagate(False)
        logo_frame = make_frame(self.nav, bg=C_FOREST); logo_frame.pack(side="left", padx=16)
        make_label(logo_frame, "ⵜⴰⵡⵓⵔⵉ", fg=C_GOLD, bg=C_FOREST, font=("Georgia", 14, "bold")).pack(side="top")
        make_label(logo_frame, "TAWURI", fg=C_CREAM, bg=C_FOREST, font=("Georgia", 10)).pack(side="top")
        nav_center = make_frame(self.nav, bg=C_FOREST); nav_center.pack(side="left", padx=20)
        self.nav_buttons = {}
        u = state.current_user; role = u.get("role", "je") if u else "je"

        if role == "admin":
            pages_nav = [("🏠 Accueil", "accueil"), ("📊 Admin", "admin")]
        elif role == "artisan":
            pages_nav = [("🏠 Accueil", "accueil"), ("👤 Profil", "profil"),
                         ("💬 Messagerie", "msg"), ("📊 Tableau de bord", "dashboard"), ("🛠 Support", "support")]
        else:
            pages_nav = [("🏠 Accueil", "accueil"), ("👤 Profil", "profil"), ("🔭 Explorer", "explore"),
                         ("💬 Messagerie", "msg"), ("📊 Tableau de bord", "dashboard"), ("📖 Guide", "guide")]

        for label, pid in pages_nav:
            btn = tk.Button(nav_center, text=label, bg=C_FOREST, fg=C_MUTED, font=FONT_SMALL, relief="flat",
                            cursor="hand2", padx=10, pady=4, bd=0,
                            activebackground=C_FOREST_M, activeforeground=C_MINT,
                            command=lambda p=pid: self._show_page(p))
            btn.pack(side="left", padx=2); self.nav_buttons[pid] = btn

        auth_frame = make_frame(self.nav, bg=C_FOREST); auth_frame.pack(side="right", padx=16)
        if u:
            make_label(auth_frame, f"{u.get('avatar', '👤')} {u['nom']}", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(side="right", padx=8)
        make_button(auth_frame, "🚪 Déconnexion", self._deconnecter, bg=C_FOREST_M, fg=C_MUTED, padx=10, pady=4).pack(side="right", padx=4)

    def _update_nav(self, active):
        for pid, btn in self.nav_buttons.items():
            btn.config(bg=C_FOREST_M if pid == active else C_FOREST, fg=C_GOLD if pid == active else C_MUTED)

    def _build_main(self):
        self.main = make_frame(self, bg=C_DARK); self.main.pack(fill="both", expand=True)

    def _show_page(self, pid):
        for w in self.main.winfo_children(): w.destroy()
        self.current_page = pid; self._update_nav(pid)
        {"accueil": self._page_accueil, "profil": self._page_profil,
         "explore": self._page_explore, "guide": self._page_guide,
         "msg": self._page_msg, "dashboard": self._page_dashboard,
         "admin": self._page_admin, "support": self._page_support}.get(pid, lambda: None)()

    def _deconnecter(self):
        state.current_user = None; show_toast(self, "👋 Déconnecté"); self._show_auth_screen()

    # ══════════════════════════════════════
    # PAGE ACCUEIL
    # ══════════════════════════════════════
    def _page_accueil(self):
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        hero = make_frame(inner, bg=C_FOREST); hero.pack(fill="x")
        make_label(hero, "ⵜⴰⵡⵓⵔⵉ", fg=C_GOLD, bg=C_FOREST, font=("Helvetica", 28)).pack(pady=(40, 4))
        make_label(hero, "L'Artisanat à portée de main", fg=C_CREAM, bg=C_FOREST, font=FONT_HERO).pack(pady=4)
        make_label(hero, "« Chaque geste est un héritage, chaque création est une âme. »",
                   fg=C_MUTED, bg=C_FOREST, font=("Helvetica", 12, "italic")).pack(pady=8)
        make_label(hero, "Connectez-vous avec les maîtres artisans du Maroc. Apprenez, créez, transmettez.",
                   fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(pady=4)

        arts_section = make_frame(inner, bg=C_DARK); arts_section.pack(fill="x", padx=40, pady=30)
        make_label(arts_section, "LES ARTS MAROCAINS", fg=C_GOLD, bg=C_DARK, font=FONT_SMALL).pack(anchor="w")
        make_label(arts_section, "Notre Patrimoine", fg=C_CREAM, bg=C_DARK, font=FONT_TITLE).pack(anchor="w", pady=(4, 20))
        arts_data = [("🏺", "Poterie", "Art ancestral façonné à la main, motifs tifinagh."),
                     ("🪡", "Tissage", "Tapis et tapisseries aux symboles traditionnels."),
                     ("🪙", "Bijouterie", "Argent, corail, ambre — orfèvrerie du Souss."),
                     ("🪵", "Bois sculpté", "Thuya et cèdre ciselés d'Essaouira."),
                     ("🎨", "Maroquinerie", "Cuir tanné selon des techniques ancestrales."),
                     ("🪔", "Zellige", "Mosaïques de faïence colorée, signature de Fès.")]
        grid = make_frame(arts_section, bg=C_DARK); grid.pack(fill="x")
        for idx, (em, nom, desc) in enumerate(arts_data):
            col = idx % 3; c = card_frame(grid, bg=C_FOREST)
            c.grid(row=idx // 3, column=col, padx=8, pady=8, sticky="nsew")
            grid.grid_columnconfigure(col, weight=1)
            make_label(c, em, fg=C_TEXT, bg=C_FOREST, font=("Helvetica", 40)).pack(pady=(16, 4))
            make_label(c, nom, fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack()
            make_label(c, desc, fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL, wraplength=200).pack(pady=(4, 16), padx=10)

        insta_card = card_frame(inner, bg=C_FOREST_M); insta_card.pack(fill="x", padx=40, pady=(10, 30))
        make_label(insta_card, "📸 Suivez nos créations sur Instagram !", fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(pady=(12, 4))
        insta_link = "https://www.instagram.com/tawu.ri?igsh=dHEwN3VvNG5ocWht&utm_source=qr"
        lk = tk.Label(insta_card, text=insta_link, fg=C_GOLD, bg=C_FOREST_M, font=FONT_SMALL, cursor="hand2", underline=True)
        lk.pack(pady=(0, 8))
        lk.bind("<Button-1>", lambda e: subprocess.run(["xdg-open", insta_link]) if sys.platform != "win32" else os.startfile(insta_link))

    # ══════════════════════════════════════
    # PAGE PROFIL
    # ══════════════════════════════════════
    def _page_profil(self):
        if not state.is_logged_in():
            _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
            card = card_frame(inner, bg=C_FOREST); card.pack(padx=40, pady=60, fill="x")
            make_label(card, "👤 Accès au profil", fg=C_GOLD, bg=C_FOREST, font=FONT_TITLE).pack(pady=(30, 8))
            make_label(card, "Vous n'êtes pas connecté(e).", fg=C_CREAM, bg=C_FOREST, font=FONT_BODY).pack()
            make_button(card, "🔓 Se connecter / S'inscrire", self._show_auth_screen, bg=C_FOREST_L).pack(pady=20)
            return
        self._profil_connected()

    def _profil_connected(self):
        u = state.current_user
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        header = card_frame(inner, bg=C_FOREST); header.pack(fill="x", padx=30, pady=20)
        h_row = make_frame(header, bg=C_FOREST); h_row.pack(fill="x", padx=24, pady=20)
        av = make_frame(h_row, bg=C_FOREST_M, width=72, height=72); av.pack(side="left", padx=(0, 20))
        av.pack_propagate(False)
        make_label(av, u.get("avatar", "👤"), fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
        info = make_frame(h_row, bg=C_FOREST); info.pack(side="left", fill="x", expand=True)
        make_label(info, u["nom"], fg=C_CREAM, bg=C_FOREST, font=FONT_BIG).pack(anchor="w")
        role_txt = f"🏺 Artisan — {u.get('spec', '')}" if u["role"] == "artisan" else "🧑‍🎓 Étudiant"
        make_label(info, role_txt, fg=C_MINT, bg=C_FOREST, font=FONT_BODY).pack(anchor="w")
        make_label(info, f"📧 {u['email']}", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
        if u.get("ville"): make_label(info, f"📍 {u['ville']}", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
        make_button(h_row, "Se déconnecter", self._deconnecter, bg=C_FOREST_M, fg=C_MUTED, padx=14, pady=7).pack(side="right", anchor="n")

        separator(inner, pady=0)
        tab_bar = make_frame(inner, bg=C_DARK); tab_bar.pack(fill="x", padx=30, pady=(12, 0))
        content_area = make_frame(inner, bg=C_DARK); content_area.pack(fill="both", expand=True, padx=30, pady=12)

        if u["role"] == "artisan":
            tabs = [("🗓 Calendrier RDV", "calendar", self._tab_art_calendar),
                    ("🏺 Mon catalogue", "catalogue", self._tab_art_catalogue)]
        else:
            tabs = [("🗓 Mes RDV", "rdv", self._tab_rdv),
                    ("⭐ Évaluer", "eval", self._tab_eval),
                    ("🎨 Mes créations", "creations", self._tab_creations)]

        tab_panels = {}; tab_btns = {}

        def switch_profil_tab(tid):
            for t_id, btn in tab_btns.items():
                btn.config(bg=C_SAGE if t_id == tid else C_FOREST, fg=C_CREAM if t_id == tid else C_MUTED)
            for t_id, (panel, builder) in tab_panels.items():
                for w in panel.winfo_children(): w.destroy()
                if t_id == tid: panel.pack(fill="both", expand=True); builder(panel)
                else: panel.pack_forget()

        for tid, label, builder in tabs:
            btn = tk.Button(tab_bar, text=label, bg=C_FOREST, fg=C_MUTED, font=FONT_BODY, relief="flat", cursor="hand2",
                            padx=16, pady=8, bd=0, command=lambda t=tid: switch_profil_tab(t))
            btn.pack(side="left", padx=4); tab_btns[tid] = btn
            panel = make_frame(content_area, bg=C_DARK); tab_panels[tid] = (panel, builder)

        switch_profil_tab(tabs[0][0])

    # --- Onglets étudiant ---
    def _tab_rdv(self, parent):
        _, inner, _ = scrollable_frame(parent, bg=C_DARK)
        lc = card_frame(inner, bg=C_FOREST); lc.pack(fill="x", pady=4)
        make_label(lc, "Mes rendez-vous", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 8))
        my_rdvs = state.my_rdvs()
        if not my_rdvs:
            make_label(lc, "Aucun rendez-vous. Explorez les artisans pour réserver.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(padx=20, pady=(0, 16))
            make_button(lc, "🔭 Explorer les artisans", lambda: self._show_page("explore"), bg=C_FOREST_L).pack(padx=20, pady=(0, 16), anchor="w")
        else:
            for rdv in my_rdvs:
                row = make_frame(lc, bg=C_FOREST_M); row.pack(fill="x", padx=20, pady=4)
                make_label(row, f"{rdv['artisanAvatar']} {rdv['artisan']}", fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(side="left", padx=12, pady=10)
                make_label(row, rdv["creneau"], fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(side="left")
                st_c = {"confirmé": C_MINT, "en attente": C_GOLD, "reporté": C_GOLD, "annulé": C_RED}
                make_label(row, rdv["status"], fg=st_c.get(rdv["status"], C_MUTED), bg=C_FOREST_M, font=FONT_SMALL).pack(side="left", padx=8)
                rid = rdv["id"]
                make_button(row, "Annuler", lambda r=rid: self._annuler_rdv(r), bg="#3a1a1a", fg=C_RED, padx=8, pady=4).pack(side="right", padx=12)

    def _annuler_rdv(self, rdv_id):
        for rdv in state.rdvs:
            if rdv["id"] == rdv_id: rdv["status"] = "annulé"; break
        show_toast(self, "🗑 Rendez-vous annulé"); self._show_page("profil")

    def _tab_eval(self, parent):
        _, inner, _ = scrollable_frame(parent, bg=C_DARK)
        card = card_frame(inner, bg=C_FOREST); card.pack(fill="x", pady=4)
        make_label(card, "Évaluer un artisan", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 4))
        if not state.artisans:
            make_label(card, "Aucun artisan disponible.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(padx=20, pady=(0, 16))
        else:
            for a in state.artisans:
                row = make_frame(card, bg=C_FOREST_M); row.pack(fill="x", padx=20, pady=4)
                make_label(row, f"{a['avatar']}  {a['nom']}", fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(side="left", padx=12, pady=10)
                make_label(row, f"{a['spec']} — {a['ville']}", fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(side="left")
                make_button(row, "Évaluer ★", lambda e=a["email"], n=a["nom"]: self._open_eval_dialog(e, n),
                            bg=C_FOREST_L, padx=10, pady=4).pack(side="right", padx=12)
        my_evals = state.my_evals_given()
        make_label(inner, "Mes évaluations données", fg=C_CREAM, bg=C_DARK, font=FONT_SUB).pack(anchor="w", pady=(20, 8))
        if not my_evals:
            make_label(inner, "Aucune évaluation donnée.", fg=C_MUTED, bg=C_DARK, font=FONT_BODY).pack(anchor="w")
        else:
            for ev in my_evals:
                row = make_frame(inner, bg=C_FOREST); row.pack(fill="x", pady=4)
                stars = "★" * ev["note"] + "☆" * (5 - ev["note"])
                make_label(row, f"{ev['artisanNom']} — {stars}", fg=C_GOLD, bg=C_FOREST, font=FONT_BOLD).pack(side="left", padx=12, pady=8)
                if ev.get("comment"): make_label(row, f'"{ev["comment"]}"', fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(side="left")

    def _open_eval_dialog(self, email, nom):
        def on_submit(ae, an, note, comment):
            state.evaluations.append({"artisanEmail": ae, "artisanNom": an, "etudiant": state.current_user["nom"],
                                       "note": note, "comment": comment, "date": datetime.date.today().strftime("%d/%m/%Y")})
            show_toast(self, f"⭐ Évaluation envoyée à {an} ({note}/5)"); self._show_page("profil")
        EvalDialog(self, nom, email, on_submit)

    def _tab_creations(self, parent):
        _, inner, _ = scrollable_frame(parent, bg=C_DARK)
        fc = card_frame(inner, bg=C_FOREST); fc.pack(fill="x", pady=(0, 16))
        make_label(fc, "📷 Partager une création", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 4))
        form = make_frame(fc, bg=C_FOREST); form.pack(padx=20, fill="x", pady=8)
        self.cr_fields = {}
        for lbl, key in [("Titre de la création", "titre")]:
            make_label(form, lbl, fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(4, 1))
            e = make_entry(form, width=44); e.pack(fill="x", ipady=4); self.cr_fields[key] = e
        make_label(form, "Description", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", pady=(4, 1))
        self.cr_desc = make_text(form, width=44, height=2); self.cr_desc.pack()

        # Photo upload
        self._cr_photo_path = ""
        self._cr_photo_ref = None
        photo_row = make_frame(form, bg=C_FOREST); photo_row.pack(fill="x", pady=(8, 2))
        self.cr_photo_label = make_label(photo_row, "📷 Aucune photo sélectionnée", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL)
        self.cr_photo_label.pack(side="left", padx=(0, 8))
        self.cr_preview = make_frame(form, bg=C_FOREST, height=80); self.cr_preview.pack(fill="x")

        def pick_cr_photo():
            path = filedialog.askopenfilename(
                title="Choisir une photo",
                filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"), ("Tous", "*.*")]
            )
            if path:
                self._cr_photo_path = path
                self.cr_photo_label.config(text=os.path.basename(path))
                for w in self.cr_preview.winfo_children(): w.destroy()
                photo = state.load_photo(path, (80, 70))
                if photo:
                    self._cr_photo_ref = photo
                    lbl = tk.Label(self.cr_preview, image=photo, bg=C_FOREST)
                    lbl.image = photo; lbl.pack(side="left")

        make_button(photo_row, "📂 Choisir photo", pick_cr_photo, bg=C_FOREST_M, padx=10, pady=5).pack(side="left")
        make_button(fc, "Partager ma création →", self._partager_creation, bg=C_FOREST_L).pack(padx=20, pady=16, anchor="w")

        lc = card_frame(inner, bg=C_FOREST); lc.pack(fill="x", pady=4)
        make_label(lc, "Mes créations partagées", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 8))
        my_cr = state.my_creations()
        if not my_cr:
            make_label(lc, "Aucune création partagée.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(padx=20, pady=(0, 16))
        else:
            grid = make_frame(lc, bg=C_FOREST); grid.pack(fill="x", padx=20, pady=8)
            for idx, cr in enumerate(my_cr):
                col = idx % 3; grid.grid_columnconfigure(col, weight=1)
                c = card_frame(grid, bg=C_FOREST_M)
                c.grid(row=idx // 3, column=col, padx=6, pady=6, sticky="nsew")
                # Photo
                img_frame = make_frame(c, bg=C_FOREST_M, width=100, height=80); img_frame.pack(fill="x"); img_frame.pack_propagate(False)
                if cr.get("photo_path") and os.path.exists(cr["photo_path"]):
                    photo = state.load_photo(cr["photo_path"], (100, 80))
                    if photo:
                        lbl = tk.Label(img_frame, image=photo, bg=C_FOREST_M)
                        lbl.image = photo; lbl.pack(expand=True)
                    else:
                        make_label(img_frame, "🎨", fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 28)).place(relx=0.5, rely=0.5, anchor="center")
                else:
                    make_label(img_frame, "🎨", fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 28)).place(relx=0.5, rely=0.5, anchor="center")
                body = make_frame(c, bg=C_FOREST_M); body.pack(fill="x", padx=8, pady=6)
                make_label(body, cr["titre"], fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(anchor="w")
                make_label(body, cr["date"], fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(anchor="w")

    def _partager_creation(self):
        titre = self.cr_fields["titre"].get().strip()
        desc = self.cr_desc.get("1.0", "end").strip()
        if not titre: show_toast(self, "⚠️ Donnez un titre à votre création"); return
        state.creations.append({"id": len(state.creations) + 1, "titre": titre,
                                 "desc": desc, "auteur": state.current_user["nom"],
                                 "photo_path": self._cr_photo_path,
                                 "likes": 0, "date": datetime.date.today().strftime("%d/%m/%Y")})
        show_toast(self, f"🎨 Création « {titre} » partagée !")
        self._show_page("profil")

    # --- Onglets artisan ---
    def _tab_art_calendar(self, parent):
        _, inner, _ = scrollable_frame(parent, bg=C_DARK)
        card = card_frame(inner, bg=C_FOREST); card.pack(fill="x")
        make_label(card, "🗓 Calendrier des rendez-vous", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 4))
        separator(card, pady=4)
        my_rdvs = state.my_rdvs()
        if not my_rdvs:
            make_label(card, "Aucun rendez-vous reçu.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(padx=20, pady=(0, 16))
        else:
            for rdv in my_rdvs:
                rdv_row = make_frame(card, bg=C_FOREST_M); rdv_row.pack(fill="x", padx=20, pady=6)
                ic = make_frame(rdv_row, bg=C_FOREST_M); ic.pack(side="left", padx=12, pady=10, fill="y")
                make_label(ic, f"👤 {rdv['etudiant']}", fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(anchor="w")
                make_label(ic, f"📅 {rdv['creneau']}", fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(anchor="w")
                st_c = {"confirmé": C_MINT, "reporté": C_GOLD, "annulé": C_RED}
                badge = make_label(rdv_row, rdv["status"].upper(),
                                   fg=st_c.get(rdv["status"], C_MUTED), bg=C_FOREST_M, font=FONT_LABEL)
                badge.pack(side="left", padx=10)
                rid = rdv["id"]
                btn_frame = make_frame(rdv_row, bg=C_FOREST_M); btn_frame.pack(side="right", padx=12, pady=8)

                def confirmer(r=rid, b=badge):
                    for rv in state.rdvs:
                        if rv["id"] == r: rv["status"] = "confirmé"; break
                    b.config(text="CONFIRMÉ", fg=C_MINT); show_toast(self, "✅ Rendez-vous confirmé")

                def reporter(r=rid, b=badge):
                    for rv in state.rdvs:
                        if rv["id"] == r: rv["status"] = "reporté"; break
                    b.config(text="REPORTÉ", fg=C_GOLD); show_toast(self, "📅 Rendez-vous reporté")

                if rdv["status"] != "annulé":
                    make_button(btn_frame, "✅ Confirmer", confirmer, bg=C_FOREST_L, padx=8, pady=4).pack(side="left", padx=2)
                    make_button(btn_frame, "📅 Reporter", reporter, bg=C_FOREST_M, padx=8, pady=4).pack(side="left", padx=2)

    def _tab_art_catalogue(self, parent):
        _, inner, _ = scrollable_frame(parent, bg=C_DARK)
        card = card_frame(inner, bg=C_FOREST); card.pack(fill="x")
        make_label(card, "Mon catalogue", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(16, 4))
        make_button(card, "+ Ajouter un article (avec photo)", lambda: self._open_article_dialog(None),
                    bg=C_GOLD, fg=C_DARK).pack(padx=20, pady=12, anchor="w")
        separator(card, pady=4)
        self._render_articles(card)

    def _render_articles(self, card):
        children = list(card.winfo_children())
        for w in children[4:]: w.destroy()
        my_arts = state.my_articles()
        if not my_arts:
            make_label(card, "Votre catalogue est vide.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(padx=20, pady=(0, 16))
        else:
            grid = make_frame(card, bg=C_FOREST); grid.pack(fill="x", padx=20, pady=8)
            for idx, art in enumerate(my_arts):
                col = idx % 3; grid.grid_columnconfigure(col, weight=1)
                c = card_frame(grid, bg=C_FOREST_M)
                c.grid(row=idx // 3, column=col, padx=6, pady=6, sticky="nsew")
                # Photo
                img_frame = make_frame(c, bg=C_DARK, width=110, height=90); img_frame.pack(fill="x"); img_frame.pack_propagate(False)
                if art.get("photo_path") and os.path.exists(art["photo_path"]):
                    photo = state.load_photo(art["photo_path"], (110, 90))
                    if photo:
                        lbl = tk.Label(img_frame, image=photo, bg=C_DARK)
                        lbl.image = photo; lbl.pack(expand=True)
                    else:
                        make_label(img_frame, "🏺", fg=C_TEXT, bg=C_DARK, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
                else:
                    make_label(img_frame, "🏺", fg=C_TEXT, bg=C_DARK, font=("Helvetica", 32)).place(relx=0.5, rely=0.5, anchor="center")
                body = make_frame(c, bg=C_FOREST_M); body.pack(fill="x", padx=8, pady=6)
                make_label(body, art["nom"], fg=C_CREAM, bg=C_FOREST_M, font=FONT_BOLD).pack(anchor="w")
                br = make_frame(c, bg=C_FOREST_M); br.pack(fill="x", padx=6, pady=4)
                aid = art["id"]
                make_button(br, "✏️", lambda a=aid: self._open_article_dialog(a), bg=C_FOREST_L, padx=8, pady=3).pack(side="left", padx=2)
                make_button(br, "🗑", lambda a=aid: self._delete_article(a), bg="#3a1a1a", fg=C_RED, padx=8, pady=3).pack(side="left", padx=2)

    def _open_article_dialog(self, art_id):
        article = next((a for a in state.articles if a["id"] == art_id), None) if art_id else None

        def on_save(nom, desc, photo_path):
            if art_id:
                for a in state.articles:
                    if a["id"] == art_id:
                        a["nom"] = nom; a["desc"] = desc; a["photo_path"] = photo_path; break
                show_toast(self, "✅ Article modifié")
            else:
                state.articles.append({"id": len(state.articles) + 1,
                                        "artisan": state.current_user["email"],
                                        "artisanNom": state.current_user["nom"],
                                        "nom": nom, "desc": desc, "photo_path": photo_path, "emoji": "🏺"})
                show_toast(self, "✅ Article ajouté")
            self._show_page("profil")

        ArticleDialog(self, on_save, article)

    def _delete_article(self, art_id):
        if messagebox.askyesno("Supprimer", "Supprimer cet article ?"):
            state.articles = [a for a in state.articles if a["id"] != art_id]
            show_toast(self, "🗑 Article supprimé"); self._show_page("profil")

    # ══════════════════════════════════════
    # PAGE EXPLORER (étudiant uniquement)
    # ══════════════════════════════════════
    def _page_explore(self):
        if not state.is_etudiant():
            make_label(self.main, "⛔ Explorer est réservé aux étudiants.", fg=C_RED, bg=C_DARK, font=FONT_SUB).pack(expand=True)
            return
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        header = make_frame(inner, bg=C_FOREST); header.pack(fill="x")
        make_label(header, "DÉCOUVERTE", fg=C_GOLD, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", padx=40, pady=(28, 2))
        make_label(header, "Explorez les Artisans", fg=C_CREAM, bg=C_FOREST, font=FONT_TITLE).pack(anchor="w", padx=40, pady=(0, 16))
        filter_row = make_frame(header, bg=C_FOREST); filter_row.pack(fill="x", padx=40, pady=(0, 20))
        arts_container = make_frame(inner, bg=C_DARK); arts_container.pack(fill="x", padx=40, pady=8)
        cats = ["tous", "Poterie", "Tissage", "Bijouterie", "Bois sculpté", "Maroquinerie", "Zellige"]
        filter_btns = {}

        def apply_filter(cat):
            for c2, b2 in filter_btns.items():
                b2.config(bg=C_GOLD if c2 == cat else C_FOREST_M, fg=C_DARK if c2 == cat else C_MUTED)
            self._render_artisans(arts_container, cat)

        for cat in cats:
            btn = tk.Button(filter_row, text=cat if cat != "tous" else "🔍 Tous",
                            bg=C_GOLD if cat == "tous" else C_FOREST_M,
                            fg=C_DARK if cat == "tous" else C_MUTED,
                            font=FONT_SMALL, relief="flat", cursor="hand2", padx=12, pady=5, bd=0,
                            command=lambda c=cat: apply_filter(c))
            btn.pack(side="left", padx=4); filter_btns[cat] = btn
        self._render_artisans(arts_container, "tous")

    def _render_artisans(self, container, cat_filter):
        for w in container.winfo_children(): w.destroy()

        def cat_from_spec(spec):
            for c in ["Poterie", "Tissage", "Bijouterie", "Bois sculpté", "Maroquinerie", "Zellige"]:
                if c.lower() in (spec or "").lower(): return c
            return "Autre"

        filtered = state.artisans if cat_filter == "tous" else [a for a in state.artisans if cat_from_spec(a.get("spec", "")) == cat_filter]

        if not filtered:
            card = card_frame(container, bg=C_FOREST); card.pack(fill="x", pady=20)
            make_label(card, "Aucun artisan inscrit dans cette catégorie.", fg=C_MUTED, bg=C_FOREST, font=FONT_BODY).pack(pady=20)
            make_label(card, "Invitez des artisans à rejoindre TAWURI !", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(pady=(0, 16))
            return

        make_label(container, "ATELIERS DISPONIBLES", fg=C_GOLD, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", pady=(0, 12))
        grid = make_frame(container, bg=C_DARK); grid.pack(fill="x")
        for idx, a in enumerate(filtered):
            col = idx % 3; grid.grid_columnconfigure(col, weight=1)
            card = card_frame(grid, bg=C_FOREST); card.grid(row=idx // 3, column=col, padx=8, pady=8, sticky="nsew")
            # Avatar header
            ch = make_frame(card, bg=C_FOREST_M, height=80); ch.pack(fill="x"); ch.pack_propagate(False)
            make_label(ch, a.get("avatar", "🏺"), fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 36)).place(relx=0.5, rely=0.5, anchor="center")
            # Info
            body = make_frame(card, bg=C_FOREST); body.pack(fill="x", padx=14, pady=10)
            make_label(body, a["nom"], fg=C_CREAM, bg=C_FOREST, font=FONT_BOLD).pack(anchor="w")
            make_label(body, a.get("spec", ""), fg=C_MINT, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
            make_label(body, f"📍 {a.get('ville', '')}", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
            avg = state.artisan_avg_note(a["email"])
            if avg:
                stars = "★" * round(avg) + "☆" * (5 - round(avg))
                make_label(body, f"{stars} {avg:.1f}/5", fg=C_GOLD, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")
            if a.get("bio"):
                make_label(body, a["bio"][:80] + ("..." if len(a.get("bio", "")) > 80 else ""),
                           fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL, wraplength=200).pack(anchor="w", pady=(4, 0))
            # Footer
            foot = make_frame(card, bg=C_FOREST_M); foot.pack(fill="x")
            make_label(foot, f"À partir de {a.get('prix', 0)} DH", fg=C_GOLD, bg=C_FOREST_M, font=FONT_SMALL).pack(side="left", padx=12, pady=8)
            ae = a
            make_button(foot, "👁 Voir profil", lambda art=ae: ArtisanProfileDialog(self, self, art),
                        bg=C_FOREST_L, padx=10, pady=5).pack(side="right", padx=12, pady=6)

    # ══════════════════════════════════════
    # PAGE GUIDE (étudiant uniquement)
    # ══════════════════════════════════════
    def _page_guide(self):
        if state.is_artisan():
            make_label(self.main, "⛔ Le Guide est réservé aux étudiants.", fg=C_RED, bg=C_DARK, font=FONT_SUB).pack(expand=True)
            return
        if not state.guide_actif:
            make_label(self.main, "📖 Le Guide a été temporairement supprimé par l'administrateur.",
                       fg=C_MUTED, bg=C_DARK, font=FONT_BODY).pack(expand=True)
            return

        outer = make_frame(self.main, bg=C_CREAM_DOC); outer.pack(fill="both", expand=True)
        sidebar = card_frame(outer, bg=C_FOREST, width=220); sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
        logo_box = make_frame(sidebar, bg=C_DARK); logo_box.pack(fill="x")
        make_label(logo_box, "📖 GUIDE", fg=C_GOLD, bg=C_DARK, font=("Georgia", 14, "bold")).pack(pady=(16, 2))
        make_label(logo_box, "Artisanat Marocain", fg=C_CREAM, bg=C_DARK, font=("Helvetica", 8)).pack(pady=(0, 12))
        tk.Frame(sidebar, bg=C_GOLD, height=2).pack(fill="x")

        docs = [("🏺", "Poterie", "poterie"), ("🪡", "Tissage", "tissage"), ("🪙", "Bijouterie", "bijoux"),
                ("🪵", "Bois sculpté", "bois"), ("🎨", "Maroquinerie", "maroquinerie"), ("🪔", "Zellige", "zellige")]
        content_area = make_frame(outer, bg=C_CREAM_DOC); content_area.pack(side="left", fill="both", expand=True)
        doc_panels = {}; doc_btns = {}

        def switch_doc(did):
            gdata = state.guide_data.get(did, {})
            col = gdata.get("couleur", C_FOREST)
            for d, b in doc_btns.items():
                is_active = (d == did)
                b.config(bg=col if is_active else C_FOREST, fg="white" if is_active else C_MUTED,
                         font=("Helvetica", 10, "bold") if is_active else FONT_SMALL)
            for d, p in doc_panels.items():
                if d == did: p.pack(fill="both", expand=True)
                else: p.pack_forget()

        for em, label, did in docs:
            btn = tk.Button(sidebar, text=f"  {em}  {label}", bg=C_FOREST, fg=C_MUTED, font=FONT_SMALL,
                            relief="flat", cursor="hand2", padx=8, pady=11, anchor="w", bd=0,
                            activebackground=C_FOREST_M, activeforeground=C_GOLD,
                            command=lambda d=did: switch_doc(d))
            btn.pack(fill="x"); tk.Frame(sidebar, bg=C_DARK, height=1).pack(fill="x")
            doc_btns[did] = btn
            panel = make_frame(content_area, bg=C_CREAM_DOC); doc_panels[did] = panel
            self._build_guide_panel(panel, did)

        switch_doc("poterie")

    def _build_guide_panel(self, parent, art_key):
        gdata = state.guide_data.get(art_key, {})
        if not gdata: return

        canvas_sc = tk.Canvas(parent, bg=C_CREAM_DOC, highlightthickness=0)
        vsb = ttk.Scrollbar(parent, orient="vertical", command=canvas_sc.yview)
        inner = tk.Frame(canvas_sc, bg=C_CREAM_DOC)
        iid = canvas_sc.create_window((0, 0), window=inner, anchor="nw")

        def _cfg(e):
            canvas_sc.configure(scrollregion=canvas_sc.bbox("all"))
            canvas_sc.itemconfig(iid, width=canvas_sc.winfo_width())
        inner.bind("<Configure>", _cfg)
        canvas_sc.bind("<Configure>", lambda e: canvas_sc.itemconfig(iid, width=e.width))
        canvas_sc.configure(yscrollcommand=vsb.set)
        canvas_sc.bind_all("<MouseWheel>", lambda e: canvas_sc.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        canvas_sc.bind_all("<Button-4>", lambda e: canvas_sc.yview_scroll(-1, "units"))
        canvas_sc.bind_all("<Button-5>", lambda e: canvas_sc.yview_scroll(1, "units"))
        vsb.pack(side="right", fill="y"); canvas_sc.pack(side="left", fill="both", expand=True)

        couleur = gdata.get("couleur", "#1a3a2a")
        couleur2 = gdata.get("couleur2", "#2f6847")
        couleur3 = gdata.get("couleur3", "#f5f0e8")
        emoji = gdata.get("emoji", "🏺")
        nom = gdata.get("nom", "Artisanat")

        # Animated header
        anim_canvas = tk.Canvas(inner, height=200, bg=couleur, highlightthickness=0)
        anim_canvas.pack(fill="x")
        self._anim_angle = 0
        anim_running = [True]

        def draw_pattern(angle):
            anim_canvas.delete("all")
            w = anim_canvas.winfo_width() or 900
            h = 200
            anim_canvas.create_rectangle(0, 0, w, h, fill=couleur, outline="")
            cx, cy = w // 2, h // 2
            r_outer, r_inner = 70, 30
            pts_outer, pts_inner = [], []
            n_branches = 8
            for i in range(n_branches):
                a_o = math.radians(angle + i * 360 / n_branches)
                a_i = math.radians(angle + i * 360 / n_branches + 360 / (2 * n_branches))
                pts_outer.append((cx + r_outer * math.cos(a_o), cy + r_outer * math.sin(a_o)))
                pts_inner.append((cx + r_inner * math.cos(a_i), cy + r_inner * math.sin(a_i)))
            star_pts = []
            for o, i in zip(pts_outer, pts_inner):
                star_pts.extend([o[0], o[1], i[0], i[1]])
            if len(star_pts) >= 6:
                anim_canvas.create_polygon(star_pts, fill=couleur2, outline=C_GOLD, width=2)
            for r in [90, 110, 130]:
                anim_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=couleur2, width=1)
            for px, py in [(60, 40), (w - 60, 40), (60, 160), (w - 60, 160)]:
                r2 = 12
                anim_canvas.create_polygon([px, py - r2, px + r2, py, px, py + r2, px - r2, py], fill=C_GOLD, outline="")
            anim_canvas.create_line(40, h - 30, w - 40, h - 30, fill=C_GOLD, width=2)
            anim_canvas.create_text(cx, 80, text=emoji, font=("Helvetica", 52), fill="white")
            anim_canvas.create_text(cx, 152, text=nom.upper(), font=("Georgia", 16, "bold"), fill="white")
            anim_canvas.create_text(cx, 174, text="ⵜⴰⵡⵓⵔⵉ — TAWURI", font=("Helvetica", 9), fill=C_GOLD)

        def animate():
            if not anim_running[0]: return
            self._anim_angle = (self._anim_angle + 0.8) % 360
            draw_pattern(self._anim_angle)
            self.after(40, animate)

        anim_canvas.bind("<Destroy>", lambda e: anim_running.__setitem__(0, False))
        anim_canvas.after(100, animate)

        # PDF button
        pdf_strip = tk.Frame(inner, bg=couleur2, highlightthickness=0); pdf_strip.pack(fill="x")
        pdf_left = tk.Frame(pdf_strip, bg=couleur2); pdf_left.pack(side="left", padx=20, pady=10)
        tk.Label(pdf_left, text="📄  Guide PDF complet (4 sections) — Télécharger",
                 fg="white", bg=couleur2, font=("Helvetica", 10, "bold")).pack(anchor="w")
        if REPORTLAB_OK:
            def gen_pdf(key=art_key):
                home = os.path.expanduser("~"); docs_dir = os.path.join(home, "Documents")
                if not os.path.exists(docs_dir): docs_dir = home
                pdf_dir = os.path.join(docs_dir, "TAWURI_PDF"); os.makedirs(pdf_dir, exist_ok=True)
                ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                sp = os.path.join(pdf_dir, f"TAWURI_{key}_{ts}.pdf")
                try:
                    ok = generer_pdf_creatif(key, sp)
                    if ok:
                        show_toast(self, f"✅ PDF généré : {sp}", duration=4000)
                        if sys.platform == "darwin": subprocess.run(["open", sp])
                        elif sys.platform == "win32": os.startfile(sp)
                        else: subprocess.run(["xdg-open", sp], check=False)
                    else: messagebox.showerror("Erreur", "Impossible de générer le PDF.")
                except Exception as e: messagebox.showerror("Erreur PDF", f"Erreur : {e}")
            tk.Button(pdf_strip, text="⬇  Générer PDF", command=gen_pdf,
                      bg="white", fg=couleur, font=("Helvetica", 10, "bold"),
                      relief="flat", cursor="hand2", padx=16, pady=8, bd=0).pack(side="right", padx=16, pady=10)
        else:
            tk.Label(pdf_strip, text="pip install reportlab --break-system-packages",
                     fg="white", bg=couleur2, font=("Helvetica", 9)).pack(side="right", padx=16, pady=12)

        # Section 1: Histoire
        self._guide_section(inner, "📜 Section 1 — Histoire & origines", couleur, couleur3,
                            gdata.get("histoire", "") + "\n\n" + gdata.get("histoire_suite", ""), is_text=True)

        # Section 2: Techniques
        self._guide_section(inner, "🔧 Section 2 — Matières & techniques", couleur, C_CREAM_DOC,
                            gdata.get("techniques", ""), is_text=True)

        # Section 3: Outils
        outils = gdata.get("outils", [])
        if outils:
            self._guide_section_title(inner, "⚙️ Section 3 — Outils traditionnels", couleur, couleur3)
            outils_frame = tk.Frame(inner, bg=couleur3); outils_frame.pack(fill="x", padx=0)
            grid = tk.Frame(outils_frame, bg=couleur3); grid.pack(fill="x", padx=30, pady=16)
            for idx, (outil_nom, outil_desc) in enumerate(outils):
                col = idx % 2; grid.grid_columnconfigure(col, weight=1)
                c = tk.Frame(grid, bg="white", highlightthickness=1, highlightbackground=couleur2)
                c.grid(row=idx // 2, column=col, padx=6, pady=6, sticky="nsew")
                tk.Label(c, text=outil_nom, fg=couleur, bg="white",
                         font=("Helvetica", 10, "bold"), anchor="w", wraplength=280).pack(anchor="w", padx=12, pady=(10, 2))
                tk.Label(c, text=outil_desc, fg="#4a4a4a", bg="white",
                         font=("Helvetica", 9), anchor="w", wraplength=280, justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # Symbolisme
        if gdata.get("symbolisme"):
            self._guide_section(inner, "🔮 Symbolisme & décors", couleur, C_CREAM_DOC,
                                gdata.get("symbolisme", ""), is_text=True)

        # Régions
        regions = gdata.get("regions", [])
        if regions:
            self._guide_section_title(inner, "📍 Régions du Maroc", couleur, couleur3)
            reg_frame = tk.Frame(inner, bg=couleur3); reg_frame.pack(fill="x", padx=30, pady=(0, 16))
            for reg_nom, reg_desc in regions:
                row = tk.Frame(reg_frame, bg="white", highlightthickness=1, highlightbackground=couleur2)
                row.pack(fill="x", pady=4)
                tk.Label(row, text=reg_nom, bg=couleur, fg="white",
                         font=("Helvetica", 10, "bold"), padx=16, pady=8).pack(side="left")
                tk.Label(row, text=reg_desc, fg="#3a3a3a", bg="white",
                         font=("Helvetica", 10), wraplength=540, justify="left",
                         anchor="w").pack(side="left", padx=16, pady=8, fill="x", expand=True)

        # Conservation
        if gdata.get("conservation"):
            self._guide_section(inner, "🛡️ Section 4 — Conservation & entretien", couleur, C_CREAM_DOC,
                                gdata.get("conservation", ""), is_text=True)

    def _guide_section(self, parent, titre, couleur, bg, texte, is_text=False):
        self._guide_section_title(parent, titre, couleur, bg)
        body = tk.Frame(parent, bg=bg); body.pack(fill="x", padx=30, pady=(0, 16))
        if is_text:
            tk.Label(body, text=texte, fg="#2a2a2a", bg=bg, font=("Helvetica", 10),
                     justify="left", wraplength=720, anchor="w").pack(anchor="w", pady=8)

    def _guide_section_title(self, parent, titre, couleur, bg):
        header = tk.Frame(parent, bg=couleur, height=40); header.pack(fill="x")
        tk.Label(header, text=f"  {titre}", fg="white", bg=couleur,
                 font=("Georgia", 13, "bold")).pack(side="left", pady=10, padx=8)

    # ══════════════════════════════════════
    # PAGE MESSAGERIE
    # ══════════════════════════════════════
    def _page_msg(self):
        if not state.is_logged_in():
            make_label(self.main, "🔒 Connectez-vous pour accéder à la messagerie.", fg=C_MUTED, bg=C_DARK, font=FONT_SUB).pack(expand=True)
            return
        outer = make_frame(self.main, bg=C_DARK); outer.pack(fill="both", expand=True)
        sidebar = card_frame(outer, bg=C_FOREST, width=280); sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
        make_label(sidebar, "💬 Messagerie", fg=C_CREAM, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=16, pady=(16, 4))
        separator(sidebar, pady=4)
        u = state.current_user; contacts = state.get_contacts_for_user(u["email"])
        chat_area = make_frame(outer, bg=C_DARK); chat_area.pack(side="left", fill="both", expand=True)
        sidebar_btns = []

        def open_chat(contact, btn_clicked=None):
            for b in sidebar_btns: b.config(bg=C_FOREST)
            if btn_clicked: btn_clicked.config(bg=C_FOREST_M)
            for w in chat_area.winfo_children(): w.destroy()
            self._build_chat(chat_area, contact)

        if not contacts:
            make_label(sidebar, "Aucune conversation.", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(padx=12, pady=20)
        else:
            for c in contacts:
                msgs = state.get_messages(u["email"], c["email"])
                last = msgs[-1]["text"][:40] + "..." if msgs else "Démarrer une conversation"
                btn = tk.Button(sidebar, text=f"{c['avatar']}  {c['nom']}\n{last}",
                                bg=C_FOREST, fg=C_TEXT, font=FONT_SMALL, relief="flat", cursor="hand2",
                                pady=10, padx=12, justify="left", anchor="w", bd=0, wraplength=240)
                btn.config(command=lambda ct=c, b=btn: open_chat(ct, b))
                btn.pack(fill="x"); sidebar_btns.append(btn)
        make_label(chat_area, "Sélectionnez une conversation", fg=C_MUTED, bg=C_DARK, font=FONT_BODY).pack(expand=True)

    def _build_chat(self, parent, contact):
        header = make_frame(parent, bg=C_FOREST); header.pack(fill="x")
        make_label(header, contact["avatar"], fg=C_TEXT, bg=C_FOREST, font=("Helvetica", 24)).pack(side="left", padx=14, pady=10)
        inf = make_frame(header, bg=C_FOREST); inf.pack(side="left", pady=10)
        make_label(inf, contact["nom"], fg=C_CREAM, bg=C_FOREST, font=FONT_BOLD).pack(anchor="w")
        separator(parent, pady=0)
        u = state.current_user; other_email = contact["email"]
        msg_frame = make_frame(parent, bg=C_DARK); msg_frame.pack(fill="both", expand=True, padx=16, pady=8)
        mc = tk.Canvas(msg_frame, bg=C_DARK, highlightthickness=0)
        ms = ttk.Scrollbar(msg_frame, orient="vertical", command=mc.yview)
        mi = tk.Frame(mc, bg=C_DARK); mid = mc.create_window((0, 0), window=mi, anchor="nw")

        def upd(e=None):
            mc.configure(scrollregion=mc.bbox("all")); mc.itemconfig(mid, width=mc.winfo_width())
        mi.bind("<Configure>", upd); mc.bind("<Configure>", lambda e: mc.itemconfig(mid, width=e.width))
        mc.configure(yscrollcommand=ms.set); ms.pack(side="right", fill="y"); mc.pack(side="left", fill="both", expand=True)

        def refresh_messages():
            for w in mi.winfo_children(): w.destroy()
            for msg in state.get_messages(u["email"], other_email):
                own = (msg["from"] == u["email"]); align = "e" if own else "w"
                row = make_frame(mi, bg=C_DARK); row.pack(fill="x", pady=4)
                tk.Label(row, text=msg["text"], bg=C_FOREST_L if own else C_FOREST_M, fg=C_TEXT,
                         font=FONT_BODY, padx=12, pady=8, wraplength=340, justify="left", relief="flat").pack(anchor=align, padx=8)
                make_label(row, msg["time"], fg=C_MUTED, bg=C_DARK, font=FONT_SMALL).pack(anchor=align, padx=8)
            mc.update_idletasks(); mc.yview_moveto(1.0)

        refresh_messages(); separator(parent, pady=0)
        ib = make_frame(parent, bg=C_FOREST); ib.pack(fill="x", padx=16, pady=8)
        me = make_entry(ib, width=60); me.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        def send_message():
            text = me.get().strip()
            if not text: return
            if any(w in text.lower() for w in SPAM_WORDS):
                show_toast(self, "⚠️ Message refusé : contenu inapproprié"); me.delete(0, "end"); return
            state.add_message(u["email"], other_email, text, datetime.datetime.now().strftime("%H:%M"))
            me.delete(0, "end"); refresh_messages()

        me.bind("<Return>", lambda e: send_message())
        make_button(ib, "➤ Envoyer", send_message, bg=C_FOREST_L, padx=12, pady=6).pack(side="right")

    # ══════════════════════════════════════
    # PAGE TABLEAU DE BORD
    # ══════════════════════════════════════
    def _page_dashboard(self):
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        make_label(inner, "ⵜⴰⵡⵓⵔⵉ — VOTRE ESPACE", fg=C_GOLD, bg=C_DARK, font=FONT_SMALL).pack(anchor="w", padx=40, pady=(28, 4))
        make_label(inner, "Tableau de bord", fg=C_CREAM, bg=C_DARK, font=FONT_TITLE).pack(anchor="w", padx=40, pady=(0, 20))

        if not state.is_logged_in():
            empty = card_frame(inner, bg=C_FOREST); empty.pack(fill="x", padx=40, pady=40)
            make_label(empty, "📊", fg=C_MUTED, bg=C_FOREST, font=("Helvetica", 48)).pack(pady=(30, 8))
            make_label(empty, "Connectez-vous pour accéder à votre tableau de bord.", fg=C_TEXT, bg=C_FOREST, font=FONT_BODY).pack()
            make_button(empty, "Accéder à mon compte →", self._show_auth_screen, bg=C_FOREST_L).pack(pady=20)
            return

        u = state.current_user
        make_label(inner, f"Bonjour, {u['nom']} {u.get('avatar', '👋')}", fg=C_CREAM, bg=C_DARK, font=FONT_BIG).pack(anchor="w", padx=40)
        make_label(inner, datetime.date.today().strftime("%A %d %B %Y"), fg=C_MUTED, bg=C_DARK, font=FONT_BODY).pack(anchor="w", padx=40, pady=(4, 24))

        if u["role"] == "artisan":
            avg = state.artisan_avg_note(u["email"])
            msg_recus = sum(1 for key, msgs in state.messages.items() for m in msgs if u["email"] in key.split("_") and m["from"] != u["email"])
            kpis = [("🗓", str(len(state.my_rdvs())), "RDV reçus"), ("🏺", str(len(state.my_articles())), "Articles"),
                    ("⭐", f"{avg:.1f}/5" if avg else "—", "Note moy."), ("💬", str(msg_recus), "Messages")]
        elif u["role"] == "admin":
            all_u = len(state.users) + len(state.artisans)
            kpis = [("👥", str(all_u), "Utilisateurs"), ("🗓", str(len(state.rdvs)), "Rendez-vous"),
                    ("⭐", str(len(state.evaluations)), "Évaluations"), ("📖", "Actif" if state.guide_actif else "OFF", "Guide")]
        else:
            total_msgs = sum(1 for key, msgs in state.messages.items() for m in msgs if u["email"] in key.split("_") and m["from"] == u["email"])
            kpis = [("🗓", str(len(state.my_rdvs())), "Rendez-vous"), ("⭐", str(len(state.my_evals_given())), "Évaluations"),
                    ("🎨", str(len(state.my_creations())), "Créations"), ("💬", str(total_msgs), "Messages")]

        kpi_row = make_frame(inner, bg=C_DARK); kpi_row.pack(fill="x", padx=40, pady=(0, 24))
        for icon, val, lbl in kpis:
            kc = card_frame(kpi_row, bg=C_FOREST); kc.pack(side="left", fill="both", expand=True, padx=8)
            make_label(kc, icon, fg=C_TEXT, bg=C_FOREST, font=("Helvetica", 26)).pack(pady=(18, 4))
            make_label(kc, val, fg=C_CREAM, bg=C_FOREST, font=FONT_BIG).pack()
            make_label(kc, lbl, fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(pady=(2, 16))

        separator(inner, pady=8)
        sections = make_frame(inner, bg=C_DARK); sections.pack(fill="x", padx=40)
        sections.grid_columnconfigure(0, weight=1); sections.grid_columnconfigure(1, weight=1)

        def db_card(title, items_fn, row, col):
            c = card_frame(sections, bg=C_FOREST); c.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            make_label(c, title, fg=C_CREAM, bg=C_FOREST, font=FONT_BOLD).pack(anchor="w", padx=16, pady=(14, 8))
            items = items_fn()
            if not items:
                make_label(c, "Aucun élément.", fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", padx=16, pady=(0, 12))
            else:
                for line, cfg in items:
                    rf = make_frame(c, bg=C_FOREST); rf.pack(fill="x", padx=16, pady=2)
                    make_label(rf, "●", fg=cfg, bg=C_FOREST, font=FONT_SMALL).pack(side="left", padx=(0, 6))
                    make_label(rf, line, fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(side="left")
                make_label(c, "", bg=C_FOREST, font=FONT_SMALL).pack(pady=4)

        if u["role"] == "artisan":
            db_card("🗓 RDV reçus", lambda: [(f"👤 {r['etudiant']} — {r['creneau']}", C_GOLD) for r in state.my_rdvs()], 0, 0)
            db_card("🏺 Catalogue", lambda: [(f"🏺 {a['nom']}", C_MINT) for a in state.my_articles()], 0, 1)
            db_card("⭐ Évaluations", lambda: [(f"{e['etudiant']} — {'★' * e['note']}", C_GOLD) for e in state.my_evals_received()], 1, 0)
            recent_msgs = []
            for key, msgs in state.messages.items():
                if u["email"] in key.split("_"):
                    for m in reversed(msgs):
                        if m["from"] != u["email"]:
                            recent_msgs.append((f"{m['from'].split('@')[0]} : {m['text'][:40]}", C_MINT)); break
            db_card("💬 Messages récents", lambda: recent_msgs[:5], 1, 1)
        elif u["role"] == "admin":
            db_card("👥 Utilisateurs récents", lambda: [(f"{u2['nom']} ({u2['role']})", C_GOLD) for u2 in state.users[-5:]], 0, 0)
            db_card("🗓 Derniers RDV", lambda: [(f"{r['etudiant']} → {r['artisan']}", C_MINT) for r in state.rdvs[-5:]], 0, 1)
            db_card("📖 Guide", lambda: [("Actif — 6 artisanats documentés", C_MINT)] if state.guide_actif else [("Supprimé", C_RED)], 1, 0)
            db_card("⭐ Évaluations", lambda: [(f"{e['artisanNom']} {'★' * e['note']}", C_GOLD) for e in state.evaluations[-5:]], 1, 1)
        else:
            db_card("🗓 Mes RDV", lambda: [(f"{r['artisanAvatar']} {r['artisan']} — {r['creneau']}", C_GOLD) for r in state.my_rdvs()], 0, 0)
            db_card("⭐ Mes évaluations", lambda: [(f"{e['artisanNom']} {'★' * e['note']}", C_GOLD) for e in state.my_evals_given()], 0, 1)
            db_card("🎨 Mes créations", lambda: [(f"🎨 {c['titre']} — {c['date']}", C_MINT) for c in state.my_creations()], 1, 0)
            total_s = sum(1 for key, msgs in state.messages.items() for m in msgs if u["email"] in key.split("_") and m["from"] == u["email"])
            db_card("💬 Messages", lambda: [(f"Envoyés : {total_s}", C_SAGE)], 1, 1)

    # ══════════════════════════════════════
    # PAGE SUPPORT (artisan seulement)
    # ══════════════════════════════════════
    def _page_support(self):
        if not state.is_artisan():
            make_label(self.main, "⛔ Accès réservé aux artisans.", fg=C_RED, bg=C_DARK, font=FONT_SUB).pack(expand=True)
            return
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        header = make_frame(inner, bg=C_FOREST); header.pack(fill="x")
        make_label(header, "🛠 SUPPORT ARTISAN", fg=C_GOLD, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w", padx=40, pady=(28, 2))
        make_label(header, "Centre d'aide TAWURI", fg=C_CREAM, bg=C_FOREST, font=FONT_TITLE).pack(anchor="w", padx=40, pady=(0, 16))
        sections_data = [
            ("1. Créer votre compte artisan",
             "• Depuis la page d'accueil, cliquez sur 🏺 Artisan lors de l'inscription.\n"
             "• Remplissez : nom, téléphone, mot de passe, ville.\n"
             "• Choisissez votre spécialité parmi les 6 artisanats disponibles.\n"
             "• L'inscription est entièrement gratuite."),
            ("2. Gérer votre calendrier de rendez-vous",
             "• Rendez-vous dans Profil → onglet 🗓 Calendrier RDV.\n"
             "• Les demandes des étudiants apparaissent automatiquement.\n"
             "• Cliquez ✅ Confirmer ou 📅 Reporter selon votre disponibilité."),
            ("3. Gérer votre catalogue avec photos",
             "• Dans Profil → onglet 🏺 Mon catalogue.\n"
             "• Cliquez '+ Ajouter un article (avec photo)' pour créer une fiche.\n"
             "• Renseignez : nom, description et joignez une photo.\n"
             "• Les étudiants voient vos photos depuis la page Explorer."),
            ("4. Utiliser la messagerie",
             "• Accédez à 💬 Messagerie depuis le menu.\n"
             "• Les étudiants ayant réservé un RDV apparaissent dans vos contacts.\n"
             "• Appuyez sur Entrée ou ➤ Envoyer pour envoyer."),

        ]
        for titre_s, contenu_s in sections_data:
            sec = card_frame(inner, bg=C_FOREST); sec.pack(fill="x", padx=40, pady=6)
            make_label(sec, titre_s, fg=C_GOLD, bg=C_FOREST, font=FONT_SUB).pack(anchor="w", padx=20, pady=(12, 4))
            for line in contenu_s.split("\n"):
                if not line.strip(): continue
                make_label(sec, line, fg=C_MUTED, bg=C_FOREST, font=FONT_BODY, justify="left", wraplength=700).pack(anchor="w", padx=28, pady=1)
            make_label(sec, "", bg=C_FOREST, font=FONT_SMALL).pack(pady=4)

    # ══════════════════════════════════════
    # PAGE ADMIN
    # ══════════════════════════════════════
    def _page_admin(self):
        _, inner, _ = scrollable_frame(self.main, bg=C_DARK)
        badge = card_frame(inner, bg="#1a0a00"); badge.pack(anchor="w", padx=40, pady=(28, 4))
        make_label(badge, "🔒 Interface Administrateur TAWURI — Accès restreint",
                   fg=C_GOLD, bg="#1a0a00", font=FONT_LABEL).pack(padx=16, pady=8)
        make_label(inner, "Gestion TAWURI", fg=C_CREAM, bg=C_DARK, font=FONT_TITLE).pack(anchor="w", padx=40, pady=(8, 4))

        # Guide management card
        guide_card = card_frame(inner, bg=C_FOREST_M); guide_card.pack(fill="x", padx=40, pady=(0, 20))
        guide_left = make_frame(guide_card, bg=C_FOREST_M); guide_left.pack(side="left", padx=16, pady=12)
        status_guide = "✅ Guide actif — visible par les étudiants" if state.guide_actif else "❌ Guide supprimé — non visible"
        col_guide = C_MINT if state.guide_actif else C_RED
        make_label(guide_left, "📖 Guide Artisanal", fg=C_GOLD, bg=C_FOREST_M, font=FONT_SUB).pack(anchor="w")
        make_label(guide_left, status_guide, fg=col_guide, bg=C_FOREST_M, font=FONT_SMALL).pack(anchor="w")
        make_button(guide_card, "🎨 Gérer le guide",
                    lambda: GuideManagerDialog(self, self),
                    bg=C_GOLD, fg=C_DARK, padx=18, pady=10).pack(side="right", padx=16, pady=12)

        # Users table — ADMIN account NOT shown
        make_label(inner, "Gestion des comptes", fg=C_CREAM, bg=C_DARK, font=FONT_SUB).pack(anchor="w", padx=40, pady=(8, 8))
        table = card_frame(inner, bg=C_FOREST); table.pack(fill="x", padx=40, pady=4)
        hr = make_frame(table, bg=C_FOREST_M); hr.pack(fill="x")
        for col in ["Utilisateur", "Rôle", "Ville", "Statut", "Actions"]:
            make_label(hr, col, fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL, width=14).pack(side="left", padx=12, pady=8)
        separator(table, pady=0)

        all_users = state.artisans + [u for u in state.users if u["role"] != "artisan"]

        statuts = {}
        for u in all_users:
            email = u["email"]
            if email not in statuts:
                statuts[email] = tk.StringVar(value=state.get_statut(email))

            row = make_frame(table, bg=C_FOREST); row.pack(fill="x")
            inf = make_frame(row, bg=C_FOREST, width=180); inf.pack(side="left", padx=12, pady=8, fill="y")
            make_label(inf, f"{u.get('avatar', '')} {u['nom']}", fg=C_CREAM, bg=C_FOREST, font=FONT_BOLD).pack(anchor="w")
            make_label(inf, u["email"], fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL).pack(anchor="w")

            role_colors = {"artisan": C_GOLD, "je": C_MINT}
            role_labels = {"artisan": "Artisan", "je": "Étudiant"}
            make_label(row, role_labels.get(u["role"], u["role"]),
                       fg=role_colors.get(u["role"], C_MUTED), bg=C_FOREST, font=FONT_SMALL, width=10).pack(side="left", padx=8)
            make_label(row, u.get("ville", "—"), fg=C_MUTED, bg=C_FOREST, font=FONT_SMALL, width=10).pack(side="left", padx=8)

            status_lbl = make_label(row, "", fg=C_MINT, bg=C_FOREST, font=FONT_SMALL, width=10); status_lbl.pack(side="left", padx=8)

            def update_status(sv, lbl, em):
                v = sv.get(); lbl.config(text=v, fg={"Actif": C_MINT, "Bloqué": C_RED, "Restreint": C_GOLD}.get(v, C_MUTED))
                state.set_statut(em, v)

            statuts[email].trace_add("write", lambda *_, sv=statuts[email], lbl=status_lbl, em=email: update_status(sv, lbl, em))
            update_status(statuts[email], status_lbl, email)

            act = make_frame(row, bg=C_FOREST); act.pack(side="right", padx=12, pady=4)
            ek = email
            make_button(act, "✅ Activer",
                        lambda e=ek: (statuts[e].set("Actif"), show_toast(self, f"✅ Activé : {e}")),
                        bg=C_FOREST_L, padx=8, pady=3).pack(side="left", padx=2)
            make_button(act, "⚠️ Restreindre",
                        lambda e=ek: (statuts[e].set("Restreint"), show_toast(self, f"⚠️ Restreint : {e}")),
                        bg=C_FOREST_M, padx=8, pady=3).pack(side="left", padx=2)
            make_button(act, "🚫 Bloquer",
                        lambda e=ek: (statuts[e].set("Bloqué"), show_toast(self, f"🚫 Bloqué : {e}")),
                        bg="#3a1a1a", fg=C_RED, padx=8, pady=3).pack(side="left", padx=2)
            separator(table, bg=C_DARK, pady=0)

        # Stats
        make_label(inner, "Statistiques de la plateforme", fg=C_CREAM, bg=C_DARK, font=FONT_SUB).pack(anchor="w", padx=40, pady=(24, 8))
        stats_row = make_frame(inner, bg=C_DARK); stats_row.pack(fill="x", padx=40, pady=(0, 30))
        stats = [("👥", str(len(all_users)), "Utilisateurs"), ("🗓", str(len(state.rdvs)), "Rendez-vous"),
                 ("⭐", str(len(state.evaluations)), "Évaluations"),
                 ("💬", str(sum(len(v) for v in state.messages.values())), "Messages"),
                 ("📖", "✅" if state.guide_actif else "❌", "Guide")]
        for icon, val, lbl in stats:
            sc = card_frame(stats_row, bg=C_FOREST_M); sc.pack(side="left", fill="both", expand=True, padx=6)
            make_label(sc, icon, fg=C_TEXT, bg=C_FOREST_M, font=("Helvetica", 22)).pack(pady=(12, 2))
            make_label(sc, val, fg=C_GOLD, bg=C_FOREST_M, font=FONT_BIG).pack()
            make_label(sc, lbl, fg=C_MUTED, bg=C_FOREST_M, font=FONT_SMALL).pack(pady=(0, 12))


# ════════════════════════════════════════
# LANCEMENT
# ════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 60)
    print("  ⵜⴰⵡⵓⵔⵉ — TAWURI  |  Artisanat Marocain")
    print("  Code Admin : 4444")
    print("  Email Admin : admin@tawuri.ma")
    print("  Étudiants : @uca.ac.ma uniquement")
    print("  Artisans : connexion par téléphone")
    print("=" * 60)
    if not REPORTLAB_OK:
        print("⚠️  reportlab non installé — PDF désactivé")
        print("   → pip install reportlab --break-system-packages")
    else:
        print("✅  reportlab OK — PDF 4 pages activés")
    print("=" * 60)
    app = TawuriApp()
    app.mainloop()