// SPDX-License-Identifier: LGPL-3.0-only
// Original Far Orbits sky and altitude artwork. No source images or npm packages.
// node scripts/draw_skies.mjs [--check]  (Node.js 22.2 or newer)

import assert from 'node:assert/strict'
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { crc32, deflateSync } from 'node:zlib'

const resources = new URL('../src/main/resources/', import.meta.url)
const namespace = 'stellaris_far_orbits'
const assets = 'assets/' + namespace + '/'
const check = process.argv[2] === '--check'
assert(process.argv.length === (check ? 3 : 2), 'Usage: node scripts/draw_skies.mjs [--check]')

function palette(colours) {
    return colours.split(' ').map(hex => {
        assert.match(hex, /^[0-9a-f]{6}$/)
        return Number.parseInt(hex, 16)
    })
}

function mix(a, b, f) {
    const channel = shift => Math.round((a >> shift & 255) * (1 - f) + (b >> shift & 255) * f)
    return channel(16) << 16 | channel(8) << 8 | channel(0)
}

// Each row in a chart is one pixel high. Dots leave the sky visible behind a landscape.
function chart(name, colours, rows, width) {
    const paints = palette(colours)
    return rows.map((row, y) => {
        assert.equal(row.length, width, name + ' row ' + y + ' width: ' + row)
        return [...row].map(ch => {
            if (ch === '.') return null
            const paint = paints[Number.parseInt(ch, 16)]
            assert.notEqual(paint, undefined, name + ' row ' + y + ' paint ' + ch)
            return paint
        })
    })
}

const skies = new Map()

// Sky Aesthetics draws one face of a Minecraft world. Keep the whole square opaque.
// Light falls across the northwest edge. The terminator wraps towards the lower right.
function body(id, colours, night, rows) {
    const pixels = chart(id, colours, rows, 16)
    assert.equal(pixels.length, 16, id)
    assert(!skies.has(id))
    const shaded = pixels.map((row, y) => row.map((colour, x) => {
        assert.notEqual(colour, null)
        if (night === null) return colour // The Sun emits its own light.
        const near = Math.min(x, y)
        const far = Math.min(15 - x, 15 - y)
        const radius = (x + 3) ** 2 + (y + 1) ** 2
        const shade = radius > 476 ? 0.6 : radius > 370 ? 0.43 : radius > 294 ? 0.25
            : radius > 226 ? 0.12 : radius > 140 ? 0.05 : 0
        const lit = mix(colour, night, shade)
        if (near === 0) return mix(lit, 0xfff9de, 0.23)
        if (far === 0) return mix(lit, night, 0.19)
        if (near === 1) return mix(lit, 0xfff9de, 0.09)
        return lit
    }))
    skies.set(id, shaded)
}

// Ceres. The pale Vinalia flecks surround the bright core of Occator.
body('ceres', '292839 434151 625e6b 787583 908d91 aca49d c7bba8 cce7e6 fcffed', 0x201b38, [
    '3344332322343223',
    '4343232211244333',
    '3322213234453344',
    '3221233444544332',
    '4433344432223343',
    '4544343211211333',
    '3354332178771244',
    '2233331288642143',
    '2234232176453243',
    '3444333324565334',
    '3432223445533433',
    '3321123333432123',
    '4441243222321234',
    '3444532113444543',
    '2344333244443332',
    '3343444533322212',
])

// Ganymede. Grooved ridges cut through broad, dark patches of old crust.
body('ganymede', '3c3443 594852 735b57 907566 b1957c c4b59d dcd6c4 dae5e4 fdf5e1', 0x30253e, [
    '7656555566778877',
    '5564543445567788',
    '4422554323455667',
    '2201345432224456',
    '2111126554332344',
    '2101123666443344',
    '2222422456555453',
    '3445653436566521',
    '4543235765553311',
    '5232122665532112',
    '3211123454654111',
    '3422235623466422',
    '4334566212246643',
    '4456654311124553',
    '6665534443224566',
    '7556677665544555',
])

// Io. Yellow sulphur fields, volcanic calderas and the red halo of Pele.
body('io', '321e2c 6d3030 ba4323 f28631 d59e34 f5c849 fde87e fff4c1 a4793d', 0x48203b, [
    '6556477666653884',
    '5681456667648185',
    '5581355456544544',
    '4454558665544565',
    '5445644558865666',
    '6756522225466516',
    '6665233332565545',
    '6552344143236644',
    '5582380013265445',
    '4542358183255484',
    '4565234432585334',
    '6776522224583556',
    '5666655345555665',
    '4545686145666414',
    '4814565553434145',
    '5656777664555556',
])

// Enceladus. Clean blue ice and long parallel fractures at the pole.
body('enceladus', '234970 266d96 4a98b7 72bacc 95d5df b0e6ea d3f3f4 edfcf8 fffff4', 0x243369, [
    '7777666788876665',
    '7665577788777656',
    '6545677766776546',
    '7456787655676655',
    '5766776546677776',
    '6877653366776655',
    '7776534667665436',
    '7666546677544567',
    '6556677664457766',
    '5566766444677665',
    '6654445577766543',
    '3435567666543245',
    '6666655432155432',
    '5543212455432156',
    '3214554321456666',
    '5543324566667654',
])

// Titan. A cold high haze above ochre clouds and a dim equatorial belt.
body('titan', '282b54 395979 588899 85b0ab 99623f bc793e d99950 eeb768 f8d88a ffe8a9', 0x352144, [
    '2222221111111110',
    '3322222222111111',
    '7778888333332221',
    '9899998888888333',
    '7888899988888877',
    '7777888888777776',
    '6666677777777766',
    '7655566666776665',
    '6655544445555555',
    '6666555555444445',
    '7776666666555555',
    '7777766556666666',
    '8877777777777666',
    '7777787777777777',
    '6666777777777322',
    '2222333333222111',
])

// Pluto. The two lobes of Tombaugh Regio meet at a tip above the dark equator.
body('pluto', '3d2735 6f3d3b 985446 b67454 c99479 d9ad90 edcba6 eedccb f5e9d7 fff8e6', 0x311e41, [
    '6667687888876666',
    '5655677778765566',
    '6564466776654455',
    '4464455555543445',
    '3456665557876544',
    '3346787567887654',
    '2237899768887644',
    '1027899888887534',
    '0115889888875223',
    '1012589888753211',
    '2111358887621110',
    '3322235876432221',
    '4543334755433243',
    '5554345553332444',
    '4655455445554566',
    '6766555445656565',
])

// Charon. Rust-coloured polar cap and a bright-rimmed canyon system.
body('charon', '3c2b3d 642e35 8c4736 ab6846 72616a 917e7e b19c90 d5c3b0 f5e1c3', 0x26233f, [
    '3211123222111123',
    '3332111222211233',
    '6633332112233356',
    '5665553333356665',
    '4456545455656554',
    '5545544555654445',
    '6745666445654555',
    '5566677765566677',
    '0445664787777764',
    '6700044666640005',
    '5677740000067655',
    '4566677777755545',
    '4654455665554455',
    '5544566654455656',
    '5665766555667766',
    '6666655445556665',
])

// Barnarda C. Two violet forest continents and islands in a teal sea.
body('barnarda_c', '122f57 125270 247c8b 69cabe f9d090 753679 a74897 d474ae e5c5d7 fdf2e5', 0x1b103e, [
    '3334343322888999',
    '3456443211228889',
    '4566643201011288',
    '6677654300111122',
    '7766664300123322',
    '6867554311234432',
    '9986664311346643',
    '7999555543467654',
    '4588855543455766',
    '3434445643455576',
    '2322234433455554',
    '1101123332345543',
    '0010122111234432',
    '2111234310123222',
    '8898233210112888',
    '9998882222888899',
])

// Glacio. A mountain chain above an ice shelf with deep blue fjords.
body('glacio', '15244b 203f70 3f6890 568eb3 77bdd8 a3e0ed b9edf8 d6f2f8 e8fdff ffffff', 0x172253, [
    '7887899888877778',
    '6677887888987788',
    '5665566788877787',
    '3453435777788755',
    '1244223578975544',
    '0132101257854323',
    '1023211457664323',
    '0112345686744331',
    '1234557846322100',
    '3456787623210011',
    '4566655312100122',
    '6574534211012354',
    '6743421000134676',
    '7433211234467778',
    '6544456777788988',
    '7766778888988899',
])

// Venus. Sunlit cream cloud streams wind around a pair of darker vortices.
body('venus', '8a433c b66241 d68a54 e8a763 f5bf70 f6d384 fce6a3 fdeec2 fff8dd', 0x582442, [
    '6667777777766554',
    '7788877777765543',
    '6555678887765432',
    '4345567787654332',
    '3234556776654322',
    '2334456777654432',
    '3323445677765433',
    '4432234567787654',
    '5443223456888766',
    '6654321235788766',
    '6765421124787665',
    '5776532235887543',
    '4577665567875433',
    '3356777776654334',
    '4433456665544555',
    '5544433444455667',
])

// Mercury. A rayed impact crater and the cool rim of a second basin.
body('mercury', '302b41 493e53 64536a 826774 927877 a48b7f bfa18c d3bfaa f9e6c7', 0x211935, [
    '5534344421246654',
    '6543245323364432',
    '4533346333445443',
    '2232256432124565',
    '1134447421136655',
    '3325447423465334',
    '5432657446754234',
    '3443467775433234',
    '3223362126433445',
    '6555771237766655',
    '3344675567344334',
    '2236537645621224',
    '3465435544561125',
    '6553445544466544',
    '5432334533446653',
    '4322344521134546',
])

// Solar granules, hot loops and paired sunspots. Keep a luminous edge all around.
body('solar_surface', '902337 c93226 e95821 f27c20 f99d21 fdbb2c ffd354 ffe072 fff098 fff8c4', null, [
    '3444344455433334',
    '4555545655455443',
    '3557754686556564',
    '4468995687656444',
    '3578669796577553',
    '4673567869566743',
    '5631256788669654',
    '5420134687678654',
    '4553356798756553',
    '3567778698673344',
    '4568899876611354',
    '3576587676212453',
    '3445568987556643',
    '4554646765665454',
    '3456554654544543',
    '3334444334443333',
])

// Jupiter. Turbulent belts bend around the Great Red Spot.
body('jupiter', '8a2c2d b34b28 e36337 ff9056 956057 c99272 e5ad81 edcfaa f3e2cb fff4dd', 0x38233b, [
    '4555555455555444',
    '6667655666665555',
    '8877776677777666',
    '7788888888888887',
    '5544455556544455',
    '6665444565555444',
    '7788667788877666',
    '9999888999999888',
    '8777888888887887',
    '6555657888876555',
    '5454478333375444',
    '4454573201237445',
    '6554577322277566',
    '8877766788877888',
    '7777887777777877',
    '6556665666655566',
])

// Saturn. A diagonal ring plane crosses the amber belts. A dark gap splits the rings.
body('saturn', '412e44 71545a 946447 b28150 cb9f59 deb974 e8ce8e f0d49b f4eace fff6df', 0x34263f, [
    '3332223222233333',
    '4444444444444455',
    '5555555666666666',
    '6666666677777777',
    '6555555555555554',
    '4444444444444899',
    '6666666668899999',
    '7777788999999111',
    '7889999991111777',
    '9999911117777100',
    '9111177771000333',
    '1777710003334444',
    '1000333444455555',
    '5544444555555555',
    '4444444444444333',
    '3333233333332222',
])

// Stellaris draws a separate 8 x 11 rocket in columns 4..11. Keep graduations
// outside its path and use the sides of the landscape for bright landmarks.
const bars = new Map()

function altitude(id, companion, sky, colours, rows) {
    assert(!bars.has(id))
    const ground = chart(id, colours, rows, 12)
    const [zenith, haze, horizon] = palette(sky)
    const pixels = Array.from({length: 128}, () => Array(16).fill(null))
    const landing = 126 - ground.length
    const frame = palette('151729 293347 475870 758297 bac7cc f1efdb 5de6dc')
    for (let y = 0; y < 128; y++) {
        const end = Math.min(y, 127 - y)
        // Sixteen colour steps, with a warmer horizon in the lowest layers.
        const f = Math.round(16 * Math.min(1, y / 107) ** 2) / 16
        const air = f < 0.75 ? mix(zenith, haze, f / 0.75) : mix(haze, horizon, (f - 0.75) * 4)
        for (let x = 0; x < 16; x++) {
            const side = Math.min(x, 15 - x)
            const depth = Math.min(side, end, side + end - 4)
            if (depth < 0) continue
            if (depth < 2) {
                const lit = end < 4 ? y < 64 : x < 8
                pixels[y][x] = frame[depth === 0 ? 0 : lit ? 3 : 2]
                continue
            }
            const land = ground[y - landing]?.[x - 2]
            const colour = land ?? air
            const dim = Math.min(1, Math.max(0, (y - 80) / 40)) * Math.min(0.44, (side - 2) * 0.11)
            pixels[y][x] = mix(colour, 0x10162a, dim)
        }
    }

    // Fixed star locations keep the scale of space constant across dimensions.
    for (const [x, y] of [[5, 5], [12, 12], [6, 15], [3, 20], [11, 28], [5, 36], [12, 41],
        [7, 44], [4, 53], [10, 61], [6, 72], [3, 81], [11, 90]]) {
        pixels[y][x] = mix(pixels[y][x], 0xecfaff, y < 33 ? 0.62 : y < 63 ? 0.40 : 0.21)
    }
    const sparkle = (x, y, glow) => {
        pixels[y][x] = glow
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            pixels[y + dy][x + dx] = mix(pixels[y + dy][x + dx], glow, 0.42)
        }
    }
    sparkle(10, 9, 0xcfebff)
    sparkle(4, 39, 0x90aeca)

    // Tiny versions of the matching overhead neighbour. The other bars show the local star.
    if (companion) {
        const world = skies.get(companion)
        const size = companion === 'jupiter' ? 6 : companion === 'saturn' ? 5 : 4
        for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
            pixels[21 + y][5 + x] = world[Math.floor((y + 0.5) * 16 / size)][Math.floor((x + 0.5) * 16 / size)]
        }
        if (companion === 'saturn') {
            for (let x = 3; x <= 12; x++) {
                const y = 25 - Math.floor((x - 2) / 3)
                pixels[y][x] = 0xfcf3d0
                pixels[y + 1][x] = 0x6d4847
            }
        }
    } else if (id !== 'solar_surface') {
        const dwarf = id === 'barnarda_c' || id === 'glacio'
        const radius = id === 'mercury' || id === 'venus' ? 2 : 1
        for (let y = -radius; y <= radius; y++) for (let x = -radius; x <= radius; x++) {
            const edge = Math.max(Math.abs(x), Math.abs(y)) === radius
            pixels[23 + y][6 + x] = dwarf ? edge ? 0xd35458 : 0xffb177 : edge ? 0xd99855 : 0xffefaa
        }
    }
    // The rocket's centre goes from 121 to 8 over its 113-pixel travel.
    for (let i = 0; i <= 8; i++) {
        const y = 8 + Math.round(i * 113 / 8)
        pixels[y][2] = pixels[y][13] = frame[i % 2 ? 3 : 4]
        if (!(i % 2)) pixels[y][3] = pixels[y][12] = frame[i === 0 || i === 8 ? 6 : 5]
    }
    for (let x = 6; x < 10; x++) {
        pixels[1][x] = 0xa2ede6
        pixels[126][x] = 0xf5bc72
    }
    bars.set(id, pixels)
}

// Occator's salt deposits and a narrow inner ledge.
altitude('ceres', null, '0e1127 393852 a48b86', '242739 414059 635f70 807981 a49b93 cac1ac afe2f3 f8fff1', [
    '............',
    '...........4',
    '.........344',
    '4.......3433',
    '344...334222',
    '234444322212',
    '223332211222',
    '111111223344',
    '344556666543',
    '447777776433',
    '276676533222',
    '335443222333',
    '222221111122',
    '232111123333',
    '431223322221',
    '322111123211',
    '110012221001',
    '122111001112',
])

// Scored ice ridges with long slanted seams.
altitude('ganymede', 'jupiter', '0b1328 33445b c9a38b', '262337 473d4b 675557 93796a b5997f d7bb98 e2d8c5 fef7df', [
    '.......7....',
    '......76....',
    '..6..6657...',
    '.66.655456.6',
    '675655433565',
    '565544322453',
    '453332112342',
    '322211012231',
    '211112123455',
    '012334456664',
    '334544332232',
    '566432211223',
    '443221123456',
    '211123456543',
    '123455432211',
    '344332123344',
    '211234432211',
    '032321110110',
])

// Twin sulphur calderas and a hot lava flow.
altitude('io', 'jupiter', '150f24 533342 c06831', '291b31 4d2931 7c3033 c65128 ff8e2e ffdb55 b89940 fae476', [
    '..4.........',
    '.34.3.......',
    '..5.....4...',
    '2552...34.3.',
    '16222...5...',
    '311113.454..',
    '420013222233',
    '543112100112',
    '245321001332',
    '615443325544',
    '762223452261',
    '663211212677',
    '161013344366',
    '031344523201',
    '134523311113',
    '243221000134',
    '111100111231',
    '010012332210',
])

// Water plumes and the blue fractures of the south polar ice field.
altitude('enceladus', 'saturn', '0e1832 354f7d 84c6de', '132c4f 23507b 247d9d 23b9c8 68d5eb a1e6f6 d8fcf9 fffffd', [
    '...3........',
    '..4.........',
    '.35......4..',
    '..6.......5.',
    '..65.....54.',
    '..75.....6..',
    '6..6....56.6',
    '76.75...6767',
    '567765677675',
    '247675456542',
    '123454223321',
    '111342111256',
    '233456655655',
    '565443222214',
    '022143111013',
    '111342012343',
    '223451234521',
    '454312221111',
    '221011011001',
])

// Titan's cloud decks clear over cold methane lakes.
altitude('titan', 'saturn', '0b142b 52737f e78c3d', '171a35 2d2b44 643b3a 9d542c d78b38 f4ba5a ffe196 41617e', [
    '.55.........',
    '566555....45',
    '455...555555',
    '.......4444.',
    '...55.......',
    '4555555544..',
    '344444444445',
    '23344....344',
    '122234...233',
    '011223343322',
    '001112221101',
    '000000000000',
    '777001177770',
    '110000000117',
    '001177711100',
    '220000001222',
    '112222322111',
    '000111110001',
])

// Reddish foothills open into a wide nitrogen plain.
altitude('pluto', 'charon', '13102b 364777 d99279', '2e2236 4d2f40 824743 b06b52 cd9167 e9b890 f4debb fff3dd', [
    '..........7.',
    '.6........77',
    '76.6....7566',
    '45665..76544',
    '334555664333',
    '222234433211',
    '112212222234',
    '311111345667',
    '654566777777',
    '777765667655',
    '665544444556',
    '544333344555',
    '332112334444',
    '221223443221',
    '343321211123',
    '211110123332',
    '113222332211',
    '100011110001',
])

// Barnarda C. Jewel-coloured trees silhouetted against the sunset.
altitude('barnarda_c', null, '140e2d 70456f f9ac6a', '201638 401d55 663084 a535a0 ec65b7 f595a4 1b727b 63d7c4', [
    '..55........',
    '.5454.......',
    '443444.....4',
    '4333334...54',
    '3323223..444',
    '223222..4333',
    '.212....3222',
    '..1......12.',
    '..1...77..1.',
    '661766676716',
    '176667666677',
    '216011100061',
    '111021112001',
    '210021012112',
    '121100012221',
    '111222211011',
    '010110110100',
    '100001000001',
])

// Boulders and shattered ice, with open space beneath the central shelf.
altitude('saturn_ring', 'saturn', '0d1127 1d2039 272440', '191932 373349 575064 706474 9a897f beab90 e6d2a3 fff0cd', [
    '...65.......',
    '...31....6..',
    '...........5',
    '.6.........2',
    '.....76.....',
    '....653.....',
    '....32....76',
    '76.......654',
    '6656..767542',
    '343565654321',
    '233444332210',
    '1233221110..',
    '.0110..00...',
    '.......55...',
    '..53...21.66',
    '..21......31',
    '.....6......',
    '...........4',
])

// Prominences above the solar lava sea.
altitude('solar_surface', null, '1e0c23 731730 ee551d', '3c1227 6a1827 98201f c83218 ff6224 ff9a23 ffd945 fff7ab', [
    '..44........',
    '.4554.......',
    '45..54....4.',
    '5....5...455',
    '5....4..45.5',
    '63...44.54.5',
    '73.4.45.63.6',
    '64.54.547446',
    '565655656765',
    '456777766554',
    '334566544334',
    '422345432244',
    '543222243455',
    '454334455432',
    '324554323211',
    '211333210122',
    '100012222342',
    '231100122111',
])

// Glacio. An aurora over a glacial valley.
altitude('glacio', null, '10152c 1b586d 65c8c7', '102048 1d3668 2e639d 3d93c1 88c6e8 b9e7f8 f6fcff 60f0c6', [
    '77.......7..',
    '.777....77..',
    '...777777..7',
    '.........77.',
    '...6........',
    '..65.....6..',
    '.6545...65..',
    '65634..6545.',
    '543235654345',
    '321124322323',
    '221012112212',
    '211001011110',
    '565544556665',
    '434332223444',
    '122213321123',
    '001111012111',
    '443221123332',
    '111223321110',
    '012110011201',
])

// Sulphur clouds and folded sandstone.
altitude('venus', null, '21132c 8e4853 f8b95d', '301d32 5e2a2e 873c2f ab5231 d97833 eda74a fbd67f fff0b0', [
    '...6666.....',
    '6667777666..',
    '555556666666',
    '........4555',
    '..5555......',
    '655666655..5',
    '456655555555',
    '3445....4555',
    '223344.34434',
    '112223432223',
    '011112221111',
    '345511011332',
    '233345544444',
    '112333344332',
    '321111123322',
    '233332211111',
    '112223331110',
    '011110111001',
])

// Mercury. Stepped rim and exposed layers of a deep crater.
altitude('mercury', null, '170f23 48354a c78063', '271e36 3e304a 604362 816079 996d6d bd8671 e5aa7b f6d6a2', [
    '............',
    '7...........',
    '66........67',
    '54....7..765',
    '345..6556554',
    '235665325433',
    '122332112321',
    '611011011126',
    '455211012565',
    '234655556432',
    '112334443221',
    '210011111023',
    '333210012343',
    '112345544321',
    '011222222110',
    '210000110001',
    '132211012231',
    '011122221110',
])

// Use stored DEFLATE blocks so the PNG bytes do not depend on the zlib version.
// The mod jar compresses the textures again when it is assembled.
function uint(value) {
    const data = Buffer.alloc(4)
    data.writeUInt32BE(value)
    return data
}

function chunk(type, data) {
    const payload = Buffer.concat([Buffer.from(type), data])
    return Buffer.concat([uint(data.length), payload, uint(crc32(payload))])
}

function png(pixels) {
    const header = Buffer.concat([uint(16), uint(pixels.length), Buffer.from([8, 6, 0, 0, 0])])
    const scanlines = Buffer.concat(pixels.map(row => Buffer.concat([
        Buffer.of(0), ...row.map(c => uint(c === null ? 0 : c * 256 + 255)),
    ])))
    return Buffer.concat([
        Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', header),
        chunk('IDAT', deflateSync(scanlines, {level: 0})), chunk('IEND', Buffer.alloc(0)),
    ])
}

function definitions(path) {
    const folder = new URL(path, resources)
    return readdirSync(folder).filter(f => f.endsWith('.json'))
        .map(f => JSON.parse(readFileSync(new URL(f, folder), 'utf8')))
}

function save(folder, paintings, height, suffix) {
    const out = new URL(assets + 'textures/' + folder + '/', resources)
    if (!check) mkdirSync(out, {recursive: true})
    for (const [id, pixels] of paintings) {
        const name = id + suffix + '.png'
        const path = new URL(name, out)
        assert.equal(pixels.length, height, name)
        for (const [y, row] of pixels.entries()) {
            assert.equal(row.length, 16, name)
            for (const [x, c] of row.entries()) {
                const corner = height === 128 && Math.min(x, 15 - x) + Math.min(y, 127 - y) < 4
                assert.equal(c === null, corner, name + ' alpha at ' + x + ',' + y)
            }
        }
        const data = png(pixels)
        if (check) assert(readFileSync(path).equals(data), 'Outdated ' + name)
        else writeFileSync(path, data)
    }
}

// Require coverage of all Far Orbits bodies and surface bars used by Stellaris.
// Orbits explicitly use Stellaris's stock orbit bar.
const skyIds = definitions(assets + 'sky_aesthetics/').flatMap(s => s.sky_objects.map(o => o.texture))
const barIds = definitions('data/' + namespace + '/planets/').map(p => p.planet_bar)
assert.deepEqual(new Set([...skies.keys()].map(id => namespace + ':' + id)), new Set(skyIds))
assert.deepEqual(new Set([...bars.keys()].map(id => namespace + ':textures/planet_bar/' + id + '_planet_bar.png')),
    new Set(barIds.filter(id => id !== 'stellaris:textures/planet_bar/orbit_planet_bar.png')))

save('environment/celestial', skies, 16, '')
save('planet_bar', bars, 128, '_planet_bar')
console.log((check ? 'Verified ' : 'Drew ') + skies.size + ' sky bodies and ' + bars.size + ' altitude bars.')
