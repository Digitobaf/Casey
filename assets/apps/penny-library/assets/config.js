/* Change the filenames here when your artwork and recordings are ready.
   Paths are relative to The-Penny-Library.html. No other file needs editing. */
window.PENNY_LIBRARY_CONFIG = {
  art: {
    booth: "assets/art/booth-original/tamp (4).png",
    endOfDayTea: "assets/art/end-of-day/tea.png",
    closingDoors: { src: "assets/art/closing-doors/doors-handles.png", size: [1313,1198], bounds: [50,62,1214,1075] },
    windowScene: "assets/art/outside-labeled/EARLY MORNING.png", // Fallback for a single fixed view.
    // These progress with approvals, not elapsed time. Keep this order.
    // Use the filenames supplied in WINDOW VIEWS.zip, starting with EARLY MORNING.
    windowScenes: [
      { name: "Early morning", src: "assets/art/outside-labeled/EARLY MORNING.png" },
      { name: "Noon", src: "assets/art/outside-labeled/NOON.png" },
      { name: "Late afternoon", src: "assets/art/outside-labeled/AFTERNOON.png" },
      { name: "Evening", src: "assets/art/outside-labeled/EVENING.png" }
    ],
    patrons: [
          "assets/art/patrons-original/Character Sprites/Abigail Lovell.png",
          "assets/art/patrons-original/Character Sprites/Alex Foster.png",
          "assets/art/patrons-original/Character Sprites/Alice Gilliam.png",
          "assets/art/patrons-original/Character Sprites/Arthur Sudworth.png",
          "assets/art/patrons-original/Character Sprites/Audrey Ramirez.png",
          "assets/art/patrons-original/Character Sprites/Caroline Radcliff.png",
          "assets/art/patrons-original/Character Sprites/Charlotte Wainwright.png",
          "assets/art/patrons-original/Character Sprites/Curtis Thatch.png",
          "assets/art/patrons-original/Character Sprites/Elizabeth Heikens.png",
          "assets/art/patrons-original/Character Sprites/Emma Powell.png",
          "assets/art/patrons-original/Character Sprites/Evangeline Warren.png",
          "assets/art/patrons-original/Character Sprites/Grace Collins.png",
          "assets/art/patrons-original/Character Sprites/Harry Gable.png",
          "assets/art/patrons-original/Character Sprites/Liam York.png",
          "assets/art/patrons-original/Character Sprites/Lian Zhang.png",
          "assets/art/patrons-original/Character Sprites/Libby Talbot.png",
          "assets/art/patrons-original/Character Sprites/Oliver Dunn.png",
          "assets/art/patrons-original/Character Sprites/Quinn Abbott.png",
          "assets/art/patrons-original/Character Sprites/Rosie Dawkins.png",
          "assets/art/patrons-original/Character Sprites/Ruby Bartlett.png",
          "assets/art/patrons-original/Character Sprites/Rufus Abney.png",
          "assets/art/patrons-original/Character Sprites/Sitara Noakes.png",
          "assets/art/patrons-original/Character Sprites/Thomas Cavendish.png",
          "assets/art/patrons-original/Character Sprites/Veronica Teasley.png",
          "assets/art/patrons-original/Character Sprites/Winnie Hansard.png",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Adam Nealey.png",
          "assets/art/patrons-extended/Angus Moorhouse.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Anthony Lampkin.png",
          "assets/art/patrons-extended/Bernard Caldwell.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Celeste Campbell.png",
          "assets/art/patrons-extended/Gabrielle Faber.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Graham Irving.png",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Jane Exton.png",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Louis Mayhew.png",
          "assets/art/patrons-extended/Madeline Albrecht.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Margaret Digby.png",
          "assets/art/patrons-extended/Matteo Russo.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 1/Neville Greene.png",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Olive Mortimer.png",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Oscar Watkins.png",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Pepper Dodd.png",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Phoebe Ogilvy.png",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Poppy Vernon.png",
          "assets/art/patrons-extended/Sadie Meriweather.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Silvina Palacios.png",
          "assets/art/patrons-extended/Sophia Paget.svg",
          "assets/art/patrons-extended/Stella Glasco.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Victoria Herbert.png",
          "assets/art/patrons-extended/Vivienne Towry.svg",
          "assets/art/patrons-second-batch/Next Character Sprites 2/Walter Chu.png"
    ],
    // Transparent book cutouts, in row order: left then right, top to bottom.
    loanBooks: {
      src: "assets/art/loan-books/book-cutouts.png",
      size: [1671, 941],
      frames: [[16,28,807,158],[846,29,812,157],[13,217,810,161],[847,218,810,157],[17,407,805,138],[848,407,811,138],[15,578,807,143],[846,579,812,141],[13,754,811,154],[849,752,808,159]]
    },
    counter: "assets/art/counter.svg",
    terminalFrame: "assets/art/terminal-frame.svg",
    slipPaper: "assets/art/card-revised/card.png",
    stamp: "assets/art/stamp.svg",
    approvalInk: "assets/art/approval-original/Approved.png",
    penny: "assets/art/penny.svg",
    pennyTin: "assets/art/penny-tin.svg"
  },
  // Visible heights are fractions of the service opening; padding is accounted for.
  patronLayout: {
      "abigail-lovell": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              159,
              12,
              1112,
              1200
          ],
          "visibleHeight": 0.73,
          "child": false
      },
      "alex-foster": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              40,
              16,
              1063,
              1402
          ],
          "visibleHeight": 0.82,
          "child": false,
          "clip": "alex-foster-outline"
      },
      "alice-gilliam": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              3,
              9,
              1086,
              1448
          ],
          "visibleHeight": 0.78,
          "child": false
      },
      "arthur-sudworth": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              8,
              17,
              1081,
              1448
          ],
          "visibleHeight": 0.78,
          "child": false
      },
      "audrey-ramirez": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              199,
              20,
              1112,
              1200
          ],
          "visibleHeight": 0.65,
          "child": false
      },
      "caroline-radcliff": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              229,
              8,
              905,
              1448
          ],
          "visibleHeight": 0.68,
          "child": false
      },
      "charlotte-wainwright": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              291,
              521,
              821,
              1310
          ],
          "visibleHeight": 0.46,
          "child": true
      },
      "curtis-thatch": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              53,
              11,
              1248,
              1200
          ],
          "visibleHeight": 0.75,
          "child": false
      },
      "elizabeth-heikens": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              131,
              12,
              932,
              1448
          ],
          "visibleHeight": 0.79,
          "child": false
      },
      "emma-powell": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              235,
              16,
              1120,
              1200
          ],
          "visibleHeight": 0.72,
          "child": false
      },
      "evangeline-warren": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              71,
              5,
              1041,
              1448
          ],
          "visibleHeight": 0.8,
          "child": false
      },
      "grace-collins": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              235,
              17,
              1054,
              1200
          ],
          "visibleHeight": 0.7,
          "child": false
      },
      "harry-gable": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              4,
              12,
              1079,
              1448
          ],
          "visibleHeight": 0.65,
          "child": true
      },
      "liam-york": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              146,
              15,
              899,
              1448
          ],
          "visibleHeight": 0.6,
          "child": true
      },
      "lian-zhang": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              122,
              13,
              935,
              1448
          ],
          "visibleHeight": 0.76,
          "child": false
      },
      "libby-talbot": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              54,
              28,
              1067,
              1402
          ],
          "visibleHeight": 0.74,
          "child": false
      },
      "oliver-dunn": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              3,
              16,
              1120,
              1402
          ],
          "visibleHeight": 0.84,
          "child": false
      },
      "quinn-abbott": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              70,
              5,
              942,
              1448
          ],
          "visibleHeight": 0.79,
          "child": false
      },
      "rosie-dawkins": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              95,
              39,
              976,
              1448
          ],
          "visibleHeight": 0.74,
          "child": false
      },
      "ruby-bartlett": {
          "size": [
              1199,
              1312
          ],
          "bounds": [
              52,
              19,
              1148,
              1312
          ],
          "visibleHeight": 0.75,
          "child": false
      },
      "rufus-abney": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              7,
              42,
              1307,
              1200
          ],
          "visibleHeight": 0.65,
          "child": false
      },
      "sitara-noakes": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              72,
              71,
              1003,
              1448
          ],
          "visibleHeight": 0.78,
          "child": false
      },
      "thomas-cavendish": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              0,
              13,
              1086,
              1448
          ],
          "visibleHeight": 0.85,
          "child": false
      },
      "veronica-teasley": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              22,
              20,
              972,
              1448
          ],
          "visibleHeight": 0.79,
          "child": false
      },
      "winnie-hansard": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              156,
              19,
              905,
              1448
          ],
          "visibleHeight": 0.77,
          "child": false
      },
      "adam-nealey": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              124,
              33,
              960,
              1448
          ],
          "visibleHeight": 0.72,
          "child": false
      },
      "angus-moorhouse": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    87.0,
                    5,
                    1212.0,
                    1600
          ],
          "visibleHeight": 0.83,
          "child": false
},
      "anthony-lampkin": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              12,
              49,
              1079,
              1448
          ],
          "visibleHeight": 0.77,
          "child": false
      },
      "bernard-caldwell": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    132.0,
                    6,
                    1210.0,
                    1600
          ],
          "visibleHeight": 0.84,
          "child": false
},
      "celeste-campbell": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              97,
              23,
              1006,
              1402
          ],
          "visibleHeight": 0.83,
          "child": false
      },
      "gabrielle-faber": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    219.0,
                    20,
                    1174.0,
                    1600
          ],
          "visibleHeight": 0.77,
          "child": false
},
      "graham-irving": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              2,
              9,
              1309,
              1200
          ],
          "visibleHeight": 0.69,
          "child": false
      },
      "jane-exton": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              105,
              15,
              1182,
              1200
          ],
          "visibleHeight": 0.54,
          "child": true
      },
      "louis-mayhew": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              17,
              31,
              1058,
              1448
          ],
          "visibleHeight": 0.83,
          "child": false
      },
      "madeline-albrecht": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    260.0,
                    6,
                    1083.0,
                    1600
          ],
          "visibleHeight": 0.78,
          "child": false
},
      "margaret-digby": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              64,
              18,
              1023,
              1448
          ],
          "visibleHeight": 0.74,
          "child": false
      },
      "matteo-russo": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    1.0,
                    18,
                    1310.0,
                    1600
          ],
          "visibleHeight": 0.77,
          "child": false
},
      "neville-greene": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              138,
              25,
              987,
              1389
          ],
          "visibleHeight": 0.78,
          "child": false
      },
      "olive-mortimer": {
          "size": [
              1122,
              1402
          ],
          "bounds": [
              88,
              10,
              996,
              1402
          ],
          "visibleHeight": 0.78,
          "child": false
      },
      "oscar-watkins": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              202,
              51,
              881,
              1448
          ],
          "visibleHeight": 0.59,
          "child": true
      },
      "pepper-dodd": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              116,
              48,
              954,
              1448
          ],
          "visibleHeight": 0.75,
          "child": false
      },
      "phoebe-ogilvy": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              112,
              121,
              976,
              1448
          ],
          "visibleHeight": 0.76,
          "child": false
      },
      "poppy-vernon": {
          "size": [
              1310,
              1200
          ],
          "bounds": [
              155,
              14,
              1117,
              1200
          ],
          "visibleHeight": 0.67,
          "child": false
      },
      "sadie-meriweather": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    122.0,
                    12,
                    1155.0,
                    1600
          ],
          "visibleHeight": 0.8,
          "child": false
},
      "silvina-palacios": {
          "size": [
              1293,
              1217
          ],
          "bounds": [
              9,
              4,
              1189,
              1217
          ],
          "visibleHeight": 0.77,
          "child": false
      },
      "sophia-paget": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    177.0,
                    3,
                    1161.0,
                    1600
          ],
          "visibleHeight": 0.84,
          "child": false
},
      "stella-glasco": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    126.0,
                    1,
                    1181.0,
                    1600
          ],
          "visibleHeight": 0.79,
          "child": false
},
      "victoria-herbert": {
          "size": [
              1087,
              1447
          ],
          "bounds": [
              56,
              59,
              909,
              1447
          ],
          "visibleHeight": 0.69,
          "child": false
      },
      "vivienne-towry": {
          "size": [
                    1310,
                    1600
          ],
          "bounds": [
                    72.0,
                    11,
                    1234.0,
                    1600
          ],
          "visibleHeight": 0.79,
          "child": false
},
      "walter-chu": {
          "size": [
              1086,
              1448
          ],
          "bounds": [
              3,
              34,
              1084,
              1448
          ],
          "visibleHeight": 0.82,
          "child": false
      }
  },
  // Set a path to use your recording. null uses a quiet synthesized placeholder.
  sounds: {
      "key": null,
      "stamp": "assets/sounds/deeper.mp3",
      "bell": "assets/sounds/bell_short.mp3",
      "paper": "assets/sounds/slip/card_flip_%234-1797225415650.mp3",
      "notInCatalog": [
        "assets/sounds/not-in-catalog/ElevenLabs_2026-12-14T07_17_06_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp91_s18_sb0_se85_m2.mp3",
        "assets/sounds/not-in-catalog/ElevenLabs_2026-12-14T07_18_39_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s18_sb0_se85_m2.mp3",
        "assets/sounds/not-in-catalog/ElevenLabs_2026-12-14T07_20_18_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s18_sb0_se85_m2%20%281%29.mp3",
        "assets/sounds/not-in-catalog/ElevenLabs_2026-12-14T07_41_28_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s7_sb0_se85_m2.mp3",
        "assets/sounds/not-in-catalog/ElevenLabs_2026-12-14T07_42_03_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s7_sb0_se85_m2.mp3"
],
      "checkedOut": [
        "assets/sounds/checked-out/ElevenLabs_2026-12-13T23_37_01_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp100_s50_sb4_se61_m2.mp3",
        "assets/sounds/checked-out/ElevenLabs_2026-12-13T23_38_22_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp100_s50_sb4_se61_m2.mp3",
        "assets/sounds/checked-out/ElevenLabs_2026-12-14T07_45_52_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s7_sb0_se85_m2.mp3",
        "assets/sounds/checked-out/ElevenLabs_2026-12-14T07_47_16_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s7_sb0_se85_m2.mp3",
        "assets/sounds/checked-out/ElevenLabs_2026-12-14T07_49_45_Amelia%20-%20Enthusiastic%20and%20Expressive_pvc_sp96_s7_sb0_se85_m2.mp3"
],
      "afterStamp": [
        "assets/sounds/after-stamp/AS 1.mp3",
        "assets/sounds/after-stamp/AS 2.mp3",
        "assets/sounds/after-stamp/AS 3.mp3",
        "assets/sounds/after-stamp/AS 4.mp3",
        "assets/sounds/after-stamp/AS 5.mp3",
        "assets/sounds/after-stamp/AS 6.mp3",
        "assets/sounds/after-stamp/AS 7.mp3",
        "assets/sounds/after-stamp/AS 8.mp3",
        "assets/sounds/after-stamp/AS 9.mp3",
        "assets/sounds/after-stamp/AS 10.mp3"
      ],
      "closing": {
        "first": "assets/sounds/closing/close 1.mp3",
        "second": "assets/sounds/closing/close 2.mp3",
        "variants": [
          "assets/sounds/closing/close 3 a.mp3",
          "assets/sounds/closing/close 3 b.mp3",
          "assets/sounds/closing/close 3 c.mp3",
          "assets/sounds/closing/close 3 d.mp3",
          "assets/sounds/closing/close 3 e.mp3"
        ]
      },
      "confirm": [
        "assets/sounds/confirm/ElevenLabs_2026-12-14T02_14_21_Amelia - Enthusiastic and Expressive_pvc_sp100_s50_sb0_se85_m2.mp3",
        "assets/sounds/confirm/ElevenLabs_2026-12-14T02_15_28_Amelia - Enthusiastic and Expressive_pvc_sp100_s50_sb0_se85_m2.mp3",
        "assets/sounds/confirm/ElevenLabs_2026-12-14T02_16_00_Amelia - Enthusiastic and Expressive_pvc_sp100_s50_sb0_se85_m2.mp3"
],
      "renew": [
                "assets/sounds/renew/renew 1.mp3",
                "assets/sounds/renew/renew 2.mp3",
                "assets/sounds/renew/renew 3.mp3"
      ]
  },
  // Skip only the quiet lead-in in the supplied stamp recording; the file stays unchanged.
  soundOffsets: { stamp: 0.055 },
  volume: 0.45,
  approvalsPerDay: 10,
  patronDistanceScale: 1.12,
  afterStampProbability: 0.35,
  authorProbability: 0.5,
  notInCatalogProbability: 0.25,
  typoProbability: 0.1,
  handwritingFonts: ["PennyHand", "PennyCaveat", "PennyPatrick", "PennyHandlee", "PennyIndie", "PennyShadows"],
  storageKey: "thePennyLibrary.standalone.v1"
};
