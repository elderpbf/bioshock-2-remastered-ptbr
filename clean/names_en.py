"""The "original names" variant: put the game's own English names back into the Portuguese text.

Used by build.py --names en. Only names that keep the gender of their Portuguese form are swapped,
so articles and adjectives around them stay correct (o Paizão -> o Big Daddy, a Irmãzinha -> a Little Sister).
"""
import re

# Enemy kinds move the noun in English (Enxertado Aranha -> Spider Splicer), so the whole name is one swap.
KINDS = [
    ("Colosso Flamejante", "Colossos Flamejantes", "Fiery Brute"), ("Houdini Glacial", "Houdini Glaciais", "Wintry Houdini"),
    ("Colosso", "Colossos", "Brute"), ("Brutamontes", "Brutamontes", "Thuggish"), ("Cabeça de Chumbo", "Cabeça de Chumbo", "Leadhead"),
    ("Aranha", "Aranha", "Spider"), ("Houdini", "Houdini", "Houdini"), ("Nitro", "Nitro", "Nitro"),
    ("Mascarado", "Mascarados", "Masked"), ("Durão", "Durões", "Tough"),
]


def kinds():
    for one, many, en in KINDS:
        for a, b in (("Enxertado " + one, en + " Splicer"), ("Enxertados " + many, en + " Splicers")):
            yield a, b
            yield a.upper(), b.upper()


# longest first, so plurals and compounds win over their stems
SWAPS = [
    ("enxertado nesse traje", "enxertado nesse traje"),  # the verb (grafted), not the enemy: kept as is
    ("Enxertados Brutamontes, Cabeça de Chumbo, Aranha e Houdini", "Thuggish, Leadhead, Spider e Houdini Splicers"),
    ("Enxertados Cabeça de Chumbo e Houdini", "Leadhead e Houdini Splicers"),
] + list(kinds()) + [
    ("Paizão Série Alfa", "Alpha Series Big Daddy"), ("Paizão de Lata", "Tin Daddy"), ("Colossos", "Brutes"), ("Colosso", "Brute"),
    ("Irmãzonas", "Big Sisters"), ("Irmãzona", "Big Sister"), ("IRMÃZONAS", "BIG SISTERS"), ("IRMÃZONA", "BIG SISTER"),
    ("irmãzonas", "big sisters"), ("irmãzona", "big sister"), ("irmãzinhas", "little sisters"), ("irmãzinha", "little sister"),
    ("paizões", "big daddies"), ("paizão", "big daddy"), ("IRMÃ-\\rZINHA", "LITTLE\\rSISTER"),
    ("Sujeito Delta", "Subject Delta"), ("SUJEITO DELTA", "SUBJECT DELTA"), ("Sujeito Sigma", "Subject Sigma"), ("SUJEITO SIGMA", "SUBJECT SIGMA"),
    ("Johnny da Superfície", "Johnny Topside"), ("Covil de Minerva", "Minerva's Den"), ("COVIL DE MINERVA", "MINERVA'S DEN"),
    ("Série Alfa", "Alpha Series"), ("SÉRIE ALFA", "ALPHA SERIES"),
    ("Futurísticos Fontaine", "Fontaine Futuristics"), ("Forte Folia", "Fort Frolic"),
    ("Irmãzinhas", "Little Sisters"), ("Irmãzinha", "Little Sister"),
    ("IRMÃZINHAS", "LITTLE SISTERS"), ("IRMÃZINHA", "LITTLE SISTER"),
    ("Paizões", "Big Daddies"), ("Paizão", "Big Daddy"), ("PAIZÕES", "BIG DADDIES"), ("PAIZÃO", "BIG DADDY"),
    ("Enxertados", "Splicers"), ("Enxertadas", "Splicers"), ("Enxertado", "Splicer"), ("Enxertada", "Splicer"),
    ("ENXERTADOS", "SPLICERS"), ("ENXERTADAS", "SPLICERS"), ("ENXERTADO", "SPLICER"), ("ENXERTADA", "SPLICER"),
    ("enxertados", "splicers"), ("enxertadas", "splicers"), ("enxertado", "splicer"), ("enxertada", "splicer"),
    ("Gorilas", "Bouncers"), ("Gorila", "Bouncer"), ("Rosinhas", "Rosies"), ("Rosinha", "Rosie"),
    ("Sr. Bolhas", "Mr. Bubbles"), ("ADÃO", "ADAM"), ("EVA", "EVE"),
]
# a literal \n or \r right before a name is a line break, not a letter of the word
RX = re.compile(r"(?:(?<![\wÀ-ÿ])|(?<=\\n)|(?<=\\r))(" + "|".join(re.escape(a) for a, _ in SWAPS) + r")(?![\wÀ-ÿ])")
TO = dict(SWAPS)


def transform(text):
    return RX.sub(lambda m: TO[m.group(1)], text)
