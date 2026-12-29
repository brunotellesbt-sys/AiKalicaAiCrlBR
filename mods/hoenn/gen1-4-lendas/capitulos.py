"""Field scripts for the five side stories. Player-facing text is in English."""

from struct import pack

# The original Route 123..127 state variables are marked unused in the
# engine. Distinct tags prevent ordinary values in older saves advancing a story.
BELL, RACE, LAKE, EON, LAB = range(0x4076, 0x407B)
B, R, L, E, M = 0x3100, 0x3200, 0x3300, 0x3400, 0x3500
# Permanent hosts only. Guests appear during a scene and leave before release.
# name, map, x, y, existing graphic, movement
ACTORS = [
    ('pier', (76, 50), 6, 11, 49, 8),
    ('amalia', (37, 46), 15, 20, 30, 8),
    ('keeper', (37, 46), 24, 23, 49, 9),
    ('race', (0, 8), 17, 44, 48, 10),
    ('prints', (24, 43), 13, 39, 55, 10),
    ('plate', (98, 33), 9, 5, 55, 8),
    ('lia', (37, 3), 20, 21, 0x147, 8),
    ('uxie', (97, 22), 18, 3, 0x61, 8),
    ('mesprit', (97, 23), 8, 17, 0x61, 8),
    ('azelf', (97, 24), 16, 20, 0x61, 8),
    ('artist', (13, 10), 14, 11, 99, 8),
    ('sketch', (0, 5), 64, 17, 8, 8),
    ('archive', (46, 1), 22, 6, 0x11A, 8),
    ('trap', (46, 4), 9, 6, 0x113, 8),
    ('sailor', (13, 10), 6, 12, 0x113, 8),
    ('lookout', (37, 3), 3, 14, 0x11E, 9),
]


def memorial(s):
    s.begin('pier')
    s.eq(BELL, B + 3, 'harbor_safe')
    s.end(
        "AMALIA is on the north shore of TREASURE BEACH./SURF south from this pier. Listen for the bell!"
    )
    s.label('harbor_safe')
    s.end("The child made it home! We can hear the bell from here even in thick fog.")

    s.begin('amalia')
    s.eq(BELL, B + 3, 'lesson')
    s.eq(BELL, B + 2, 'tow')
    s.eq(BELL, B + 1, 'rope')
    s.say("AMALIA: Three bells for the three lives HO-OH saved at the tower in JOHTO.")
    s.ask("Will you ring the first bell with me?", 'later')
    s.enter(0, 14, 20, 10, alt=(14, 21))
    s.say(
        "AMALIA: This was BRASA's collar. Forty years ago my ARCANINE pulled me from a burning house./I just wanted to ask HO-OH if I could see him again."
    )
    s.sound(11)
    s.enter(0x4000 + 243, 17, 19, 9, 2)
    s.cry(243)
    s.sound(87)
    s.sound(11)
    s.sound(11)
    s.sound(256)
    s.say("@: Four? We only rang it three times!/That last one was a ship's fog bell!")
    s.say(
        "AMALIA: A boat on the reef! I saw it in RAIKOU's flash./Take this key east along the beach. The keeper is by the rocks!"
    )
    s.set(BELL, B + 1)
    s.end()
    s.label('rope')
    s.end("AMALIA: Find the keeper by the rocks east of here. We need the rope!")
    s.label('tow')
    s.enter(0, 14, 20, 10, alt=(14, 21))
    # Use the local skiff over open water. The child stays aboard until the rescue.
    s.enter(565, 11, 20, 8, 5)
    s.enter(0x4000 + 245, 14, 18, 10, 2)
    s.cry(245)
    s.say(
        "AMALIA: See where SUICUNE left prints? The sandbar runs out there./Pull when you hear the fog bell!"
    )
    s.sound(256, 38)
    s.ask("Haul in the rope?", 'later')
    s.sound(71)
    s.leave()
    s.enter(0, 14, 20, 10, alt=(14, 21))
    s.enter(565, 11, 19, 8, 5)
    s.say("@: The boat can't get any closer! A child is still on board!")
    s.cry(250)
    s.enter(0x4000 + 250, 13, 19, 9, 4)
    s.sound(136)
    s.say("HO-OH lowers a wing./@: One step! That's it. I've got you.")
    s.leave()
    s.enter(0, 14, 20, 9, alt=(14, 21))
    s.enter(565, 11, 19, 8, 5)
    s.enter(12, 13, 21, 10, 3)
    s.say(
        "AMALIA opens her hand./AMALIA: He found me under the bed. I was too scared to call out./I only wanted someone to hear his name. BRASA."
    )
    s.set(BELL, B + 3)
    s.end("The bell will hang at the lighthouse. Every ship can call for help.")
    s.label('lesson')
    s.enter(0, 14, 20, 10, alt=(14, 21))
    for note in (62, 62, 62, 69):
        s.sound(note, 16)
    s.end(
        "AMALIA: The lighthouse bell has a new pupil./@: I missed the fourth beat again.../AMALIA: From the top!"
    )
    s.begin('keeper')
    s.eq(BELL, B + 1, 'free')
    s.eq(BELL, B + 2, 'pull')
    s.eq(BELL, B + 3, 'safe')
    s.end("AMALIA is holding the memorial on the beach west of here.")
    s.label('free')
    s.enter(0, 24, 22, 8, alt=(23, 22))
    s.enter(0x4000 + 244, 26, 23, 9, 2)
    s.cry(244)
    s.say(
        "ENTEI braces a loose rock. The bell rope is caught underneath!/@: I promised her I'd look after that bell. Taking it down is the only way."
    )
    s.ask("Use AMALIA's key to free the bell rope?", 'later')
    s.sound(36)
    s.sound(71)
    s.set(BELL, B + 2)
    s.label('pull')
    s.end("The rope is free! Hurry west along the beach. Help AMALIA pull them in!")
    s.label('safe')
    s.end("That fourth bell carries right across the reef now.")


def heatran(s):
    s.begin('race')
    s.eq(RACE, R + 1, 'trail')
    s.eq(RACE, R + 2, 'magma')
    s.eq(RACE, R + 3, 'record')
    s.enter(1, 17, 45, 7, alt=(18, 45))
    s.say("@: Twenty years and nobody has beaten the first runner's time./Let's give it a try!")
    s.ask("Join the VICTORY ROAD time trial?", 'later')
    s.sound(36)
    s.say("ORGANIZER: Hold on! The metal records are gone. Even my sister's plate!")
    s.set(RACE, R + 1)
    s.label('trail')
    s.end("Talk to the hiker just west of the entrance inside VICTORY ROAD.")
    s.label('record')
    s.enter(1, 17, 45, 7, alt=(18, 45))
    s.say("ORGANIZER: We moved the course. Your friend left a new record here.")
    s.end("@: Slowest run ever./This was the one where I learned the way.")
    s.begin('prints')
    s.eq(RACE, R + 1, 'track')
    s.eq(RACE, R + 2, 'magma')
    s.eq(RACE, R + 3, 'detour')
    s.end("Want to run? Sign up at the south entrance in EVER GRANDE.")
    s.label('track')
    s.sound(42)
    s.say("HIKER: All I found was a shiny plate. No tracks on the floor.")
    s.ask("Look up at the ceiling?", 'floor')
    s.cry(485)
    s.say(
        "Hot footprints! The rock cracks with each step./The last plate bears the first runner's time. A fleck of red ash clings to it."
    )
    s.set(RACE, R + 2)
    s.label('magma')
    s.end("Find the hiker in MAGMA HEART off FIERY PATH in HOENN./Look near the north wall.")
    s.label('floor')
    s.end("Nothing but our own tracks. Where else could it walk?")
    s.label('detour')
    s.end("We marked a safer course. The little ones can sleep in peace.")
    s.begin('plate')
    s.eq(RACE, R + 2, 'seal')
    s.eq(RACE, R + 3, 'quiet')
    s.end("These prints run along the ceiling. Ask about the race in EVER GRANDE.")
    s.label('seal')
    # If the encounter is gone, stage the memory, never reset its flag.
    s.flag(6890, 'tracks', False)
    s.say("HIKER: HEATRAN has gone. Let me show you what happened here.")
    s.enter(0x4000 + 485, 5, 4, 10, 4)
    s.label('tracks')
    s.enter(1, 8, 5, 9, alt=(7, 5))
    s.enter(48, 10, 5, 9, 2, alt=(10, 6))
    s.say(
        "@: HEATRAN has been laying plates over a crack./Look down there. Little POKEMON asleep beneath the track!"
    )
    s.say(
        "ORGANIZER: My sister was the first runner. This is all I have of her time./@: I wanted her record. Now I'd like it to stay right here."
    )
    s.ask("Follow the tracks back and guide him to the crack?", 'later')
    s.sound(42)
    s.say("@: I'll draw its fire! Take the last plate!")
    s.enter(0x4000 + 76, 7, 4, 9, 3, alt=(6, 4))
    s.cry(76)
    s.sound(131)
    s.cry(485)
    s.sound(20)
    s.say("GOLEM braces against the blast. The last plate slides into place.")
    s.sound(159)
    s.set(RACE, R + 3)
    s.end("HEATRAN welds the edges shut./@: My watch! I forgot to stop it! See you in EVER GRANDE.")
    s.label('quiet')
    s.end("The plates are still warm. Not a single crack.")


def lakes(s):
    s.begin('lia')
    s.eq(LAKE, L + 8, 'children')
    s.eq(LAKE, L + 7, 'hearing')
    for i in range(1, 7):
        s.eq(LAKE, L + i, 'clues')
    s.eq(LAKE, L, 'clues')
    s.enter(2, 19, 21, 10, alt=(21, 21))
    s.say("@: I saw LIA take pages from the atlas. I told the researcher.")
    s.say("LIA: I did. I even asked UXIE to make me forget the route I drew.")
    s.ask("Help LIA recover the evidence?", 'later')
    s.set(LAKE, L)
    s.label('clues')
    s.say(
        "LIA: Find my three bags just inside the rooms in LAKE SPIRIT CAVE./You can visit them in any order."
    )
    for i in range(7):
        s.eq(LAKE, L + i, ('todo', i))
    for mask in range(7):
        s.label(('todo', mask))
        s.end(
            'Still to visit: '
            + ', '.join(
                n for bit, n in enumerate(['UXIE', 'MESPRIT', 'AZELF']) if not mask & (1 << bit)
            )
            + '.'
        )
    s.label('hearing')
    s.enter(2, 19, 21, 10, alt=(21, 21))
    s.enter(46, 20, 20, 8, 2, alt=(21, 20))
    s.say("RESEARCHER: Tell UXIE to restore it all! How else can you prove what she took?")
    s.ask("Show the altered atlas?", 'later')
    s.sound(250)
    s.say(
        "@: I saw her take those pages. I never asked why./I owe her the truth in front of everyone I told."
    )
    s.say(
        "LIA: Those prices were for the nests. I took the pages to keep them safe./I still know what you did. I just forgot the way there."
    )
    s.set(LAKE, L + 8)
    s.end("The researcher closes his book. The last route stays a secret.")
    s.label('children')
    s.enter(12, 19, 21, 10, alt=(21, 21))
    s.end(
        "LIA: Our new atlas tells you when to watch from the shore./On the page for the nests the kids painted the view."
    )
    scenes = [
        (
            'uxie',
            (17, 3),
            (19, 3),
            "Two versions of the same atlas. In the second one someone added prices beside the nests./UXIE kept the memory that proves the crime. Only the way there is missing.",
        ),
        (
            'mesprit',
            (9, 17),
            (9, 16),
            "A hurt PSYDUCK hides when the map opens./@ puts the notebook down and steps away./LIA: That's who I was trying to protect.",
        ),
        (
            'azelf',
            (17, 20),
            (16, 19),
            "AZELF waits at the shore./LIA: If I go back I'll have to admit what I did./She takes a step. AZELF meets her halfway.",
        ),
    ]
    for i, (name, rival, guest, text) in enumerate(scenes):
        s.begin(name, False)
        bit = 1 << i
        for mask in range(8):
            s.eq(LAKE, L + mask, (name, 'read') if not mask & bit else (name, 'echo'))
        s.eq(LAKE, L + 8, (name, 'echo'))
        s.end("A bag with LIA's name on it. The artist lives near the POKEMON CENTER in CERULEAN.")
        s.label((name, 'echo'))
        s.end(
            (
                "A list of prices beside the nests.",
                "A small yellow footprint.",
                "Two sets of tracks leading home.",
            )[i]
        )
        s.label((name, 'read'))
        s.enter(2, *rival)
        s.enter(0x4000 + 54 if i == 1 else 0x147, *guest, slot=2)
        if i == 1:
            s.enter(0x147, 8, 16, 8, 3)
        s.cry(480 + i)
        s.say(text)
        for mask in range(8):
            if not mask & bit:
                s.eq(LAKE, L + mask, (name, mask))
        s.go('exit')
        for mask in range(8):
            if not mask & bit:
                s.label((name, mask))
                s.set(LAKE, L + mask + bit)
                s.end(
                    "Go back to LIA in CERULEAN for the hearing."
                    if mask + bit == 7
                    else "The atlas holds one more memory."
                )


def ticket(s, item, permit, name, where):
    # The harbor consumes a presentation flag. Never issue another after sailing.
    # The item may be in the PC, or from an older distribution with no permit.
    for check in (0x47, 0x4A):
        s.raw(bytes([check]) + pack('<HH', item, 1))
        s.eq(0x800D, 1, (name, 'authorize'))
    s.raw(b'\x1a' + pack('<HH', 0x8000, item) + b'\x1a' + pack('<HH', 0x8001, 1) + b'\x09\x00')
    s.eq(0x800D, 0, 'full')
    s.label((name, 'authorize'))
    s.raw(b'\x29' + pack('<H', permit))
    if item == 728:
        s.set(0x403F, 0)  # same pending Mystery Gift as the Oldale clerk
    s.end(where)


def islands(s):
    s.begin('artist')
    s.flag(0xB5A, 'family', False)
    s.flag(0x123, 'family', False)
    s.flag(0xFF, 'family', False)
    s.eq(EON, E + 1, 'farewell')
    s.end(
        "CARTOGRAPHER: My daughter took our sketches to the east beach./Look for her on the sand below the houses. She saw two shapes over the sea."
    )

    s.begin('sketch')
    s.flag(0xB5A, 'family', False)
    s.flag(0x123, 'family', False)
    s.flag(0xFF, 'family', False)
    s.eq(EON, E + 1, 'bring')
    s.say("Mom drew this bay on their last trip. Dad drew the other shore./Look out there!")
    s.enter(0x4000 + 380, 67, 15, 10)
    s.cry(380)
    s.enter(0x4000 + 381, 69, 15, 9, 2)
    s.cry(381)
    s.say(
        "LATIAS and LATIOS trace two arcs over the water./Both drawings show the same crescent of sand."
    )
    s.ask("Turn one sketch around and line up the headlands?", 'later')
    s.sound(31)
    s.set(EON, E + 1)
    s.say("SOUTHERN ISLAND! There's Mom on Dad's sketch.../And there's Dad on hers!")
    s.label('bring')
    s.flag(0xBA9, 'framed')
    s.flag(0x1AE, 'framed')
    s.flag(0x1C8, 'framed')
    s.flag(0x1C9, 'framed')
    s.end("Show Dad how the sketches fit. He's on the right inside LILYCOVE HARBOR.")
    s.label('framed')
    s.end("Dad hung the sketches side by side. You can see them waving at each other.")
    s.label('farewell')
    s.flag(0x1C9, 'eonhome')
    s.flag(0x1C8, 'eonhome')
    s.flag(0x1AE, 'eonhome')
    s.flag(0xBA9, 'passage')
    s.say(
        "CARTOGRAPHER: We were drawing each other.../My wife would want someone to make that trip again. Take our ticket."
    )
    s.label('passage')
    ticket(
        s, 728, 0xBA9, 'eon', "Take the EON TICKET and S.S. TICKET to the sailor here in LILYCOVE."
    )
    s.label('eonhome')
    s.end("CARTOGRAPHER: I've framed the two views together. They make a perfect circle.")
    s.label('family')
    s.end(
        "After the HOENN LEAGUE visit your mother and watch the news. Bring me the story of the flying pair."
    )
    s.text_id(
        "One pulse. Two. Three./A shape above the sea traces a triangle. "
        "DEOXYS is answering us!/Take this to BIRTH ISLAND.",
        "pulse",
    )


def laboratory(s):
    s.begin('archive')
    s.flag(0x181B, 'silph', False)
    s.eq(LAB, M + 1, 'experiments')
    for i in (2, 3, 4):
        s.eq(LAB, M + i, 'harbor')
    s.say(
        "RESEARCHER: Once SILPH was safe we opened the cages here in CINNABAR./MEW came back to lead the last ones out."
    )
    s.enter(0x4000 + 151, 21, 6, 10)
    s.cry(151)
    s.sound(36)
    s.say("A wire tightens around MEW. A man bolts through the last door.")
    s.set(LAB, M + 1)
    s.label('experiments')
    s.end("Go to the last room on the right! Talk to the technician by the table.")
    s.label('silph')
    s.end("Our rescue team is still waiting for word that SILPH CO. is safe.")
    s.begin('trap')
    s.eq(LAB, M + 1, 'rescue')
    for i in (2, 3, 4):
        s.eq(LAB, M + i, 'harbor')
    s.end("Ask the researcher in the hall about the cages.")
    s.label('rescue')
    s.enter(0x135, 9, 5, 8, 1, alt=(9, 7))
    s.enter(0x4000 + 151, 8, 7, 10, 2, alt=(8, 8))
    s.enter(0x4000 + 150, 10, 7, 9, 3, alt=(10, 8))
    s.cry(150)
    s.say(
        "MEWTWO turns away from the fleeing man. MEW struggles in the wire./GIOVANNI: I know this trap. I'll hold the spring."
    )
    s.ask("Cut power to the trap?", 'later')
    s.sound(36)
    s.sound(41)
    s.cry(151)
    s.say(
        "MEWTWO lifts MEW free./GIOVANNI: I had a thousand orders ready. All it needed was a hand."
    )
    s.set(LAB, M + 2)
    s.label('harbor')
    s.end(
        "Our deckhand took the log to LILYCOVE HARBOR./The lookout by CERULEAN CAVE saw MEWTWO fly north."
    )
    s.begin('sailor')
    for i in (2, 3, 4):
        s.eq(LAB, M + i, 'map')
    s.end("I sailed with the rescue team at the CINNABAR LAB. Check the east end of the hall.")
    s.label('map')
    s.flag(0x1B0, 'return')
    s.flag(0xBCC, 'voyage')
    s.say(
        "I carried the last cage out. Look at this log! I know that little island./MEW used to play hide and seek there."
    )
    s.label('voyage')
    ticket(
        s,
        731,
        0xBCC,
        'sea',
        "Bring the OLD SEA MAP and S.S. TICKET to the sailor here. Try the tall grass on FARAWAY ISLAND.",
    )
    s.label('return')
    s.end("If the grass starts to move you know who's winning!")
    s.label('cave')
    s.eq(LAB, M + 2, 'visited')
    s.go(0x334589)
    s.label('visited')
    s.set(LAB, M + 3)
    s.go(0x334589)
    s.begin('lookout')
    s.eq(LAB, M + 2, 'watch')
    s.eq(LAB, M + 3, 'giovanni')
    s.eq(LAB, M + 4, 'goodbye')
    s.end("I saw a flash above the water. It came from the lab on CINNABAR ISLAND.")
    s.label('watch')
    s.end(
        "MEWTWO came back alone. The rules for entering CERULEAN CAVE still apply./Come see me on your way out."
    )
    s.label('giovanni')
    s.enter(0x135, 1, 14, 10, alt=(2, 15))
    s.set(LAB, M + 4)
    s.end(
        "GIOVANNI: I used to think I could call it back whenever I wanted./This time it gets to decide if it wants to see me."
    )
    s.label('goodbye')
    s.end("He waited by the water till sundown. Never went inside.")


def chapters(s):
    memorial(s)
    heatran(s)
    lakes(s)
    islands(s)
    laboratory(s)
    s.label('later')
    s.end("We can pick up here when you're ready.")
    s.label('full')
    s.end("Make room in your BAG and come back. I'll keep it safe.")
