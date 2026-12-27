/* FBF — Florida saltwater recreational regulations dataset + season evaluator.
 *
 * SOURCE: myfwc.com species pages. Every entry carries the date it was checked.
 * Regulations change, sometimes mid-season, so the widget always shows the
 * verified date and links to the FWC page rather than presenting itself as
 * authoritative. This is a fast answer, not a legal one.
 *
 * ZONES
 *   gulf     Gulf state waters, shore to 9 nm (excludes Monroe)
 *   atlantic Atlantic state waters, shore to 3 nm
 *   keys     Monroe County / Keys, where it differs from the Atlantic rule
 *
 * SEASON SHAPES
 *   {kind:'open'}                     open year-round
 *   {kind:'closed'}                   no harvest at all (catch-and-release)
 *   {kind:'closedWindows', w:[[s,e]]} open except these MM-DD windows
 *   {kind:'openWindows',   w:[[s,e]]} closed except these MM-DD windows
 * Windows are inclusive and may wrap the year end (e.g. ['12-15','01-31']).
 */
(function (root) {
  'use strict';

  var VERIFIED = '2026-08-15';
  var FWC = 'https://myfwc.com/fishing/saltwater/recreational/';

  function mmdd(d) {
    return ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  }

  // inclusive, wrap-aware
  function inWindow(today, start, end) {
    if (start <= end) return today >= start && today <= end;
    return today >= start || today <= end;   // wraps New Year
  }

  function evaluate(season, today) {
    if (!season) return { open: null, label: 'Check FWC' };
    if (season.kind === 'open') return { open: true, label: 'Open' };
    if (season.kind === 'closed') return { open: false, label: 'No harvest' };

    var i, hit = false;
    for (i = 0; i < season.w.length; i++) {
      if (inWindow(today, season.w[i][0], season.w[i][1])) { hit = true; break; }
    }
    if (season.kind === 'closedWindows') {
      return hit ? { open: false, label: 'Closed now' } : { open: true, label: 'Open now' };
    }
    return hit ? { open: true, label: 'Open now' } : { open: false, label: 'Closed now' };
  }

  var YEAR_ROUND = { kind: 'open' };

  var SPECIES = [
    {
      key: 'mullet', name: 'Mullet (bait)', group: 'Bait', guide: '/how-to-throw-a-cast-net-florida/',
      fwc: FWC + 'mullet/',
      note: 'Legal gear includes cast net. No minimum size. More restrictive limits apply in Pinellas County, and parts of Charlotte County have seasonal night closures.',
      zones: {
        atlantic: { size: 'No minimum size', bag: '50 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'VESSEL limit tightens to 50 from Sept 1 \u2013 Jan 31 (it is 100 from Feb 1 \u2013 Aug 31) \u2014 that stricter window covers the whole mullet run.' },
        gulf: { size: 'No minimum size', bag: '50 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'VESSEL limit tightens to 50 from Sept 1 \u2013 Jan 31 (it is 100 from Feb 1 \u2013 Aug 31). Pinellas County is more restrictive still.' }
      }
    },
    {
      key: 'snook', name: 'Snook', group: 'Inshore', guide: '/how-to-catch-snook-florida/',
      fwc: FWC + 'snook/', verified: '2026-12-27',
      note: 'Snook permit required in addition to a saltwater licence. Must stay whole until ashore; hook and line only.',
      zones: {
        atlantic: { size: '28–32" total length (slot)', bag: '1 per person per day',
          season: { kind: 'closedWindows', w: [['12-15', '01-31'], ['06-01', '08-31']] },
          seasonText: 'Closed Dec 15–Jan 31 and Jun 1–Aug 31' },
        gulf: { size: '28–33" total length (slot)', bag: '1 per person per day',
          season: { kind: 'closedWindows', w: [['12-01', '02-28'], ['05-01', '08-31']] },
          seasonText: 'Closed Dec 1–end of Feb and May 1–Aug 31 (Charlotte Harbor and Southwest run to Sep 30)',
          regionNote: 'Charlotte Harbor and Southwest regions stay closed through September 30, not August 31.' }
      }
    },
    {
      key: 'redfish', name: 'Redfish (red drum)', group: 'Inshore', guide: '/how-to-catch-redfish-florida/',
      fwc: FWC + 'red-drum/',
      note: 'Must stay whole until ashore. A 4-fish transport limit applies when travelling away from the water.',
      zones: {
        atlantic: { size: '18–27" total length (slot)', bag: '1 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'Indian River Lagoon is CATCH-AND-RELEASE ONLY. Northeast allows 4 per vessel; Southeast 2 per vessel.' },
        gulf: { size: '18–27" total length (slot)', bag: '1 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'Vessel limits vary: Panhandle and Big Bend 4 per vessel; Tampa Bay, Sarasota Bay, Charlotte Harbor and Southwest 2 per vessel.' }
      }
    },
    {
      key: 'seatrout', name: 'Spotted Seatrout', group: 'Inshore', guide: '/how-to-catch-spotted-seatrout-florida/',
      fwc: FWC + 'spotted-seatrout/', verified: '2026-12-27',
      note: 'Managed in 9 regions. The slot is the same statewide; the bag limit is not.',
      zones: {
        atlantic: { size: '15–19" total length (slot)', bag: '3 per person per day (2 in Indian River Lagoon)',
          season: { kind: 'closedWindows', w: [['11-01', '12-31']] },
          seasonText: 'Indian River Lagoon closed Nov 1–Dec 31; other Atlantic regions open year-round',
          regionNote: 'One fish over 19" per vessel (or per person from shore). Northeast 3/day, Indian River Lagoon 2/day, Southeast 3/day.' },
        gulf: { size: '15–19" total length (slot)', bag: '3 per person per day (5 in Big Bend)',
          season: { kind: 'closedWindows', w: [['02-01', '02-28']] },
          seasonText: 'Panhandle closed all of February; other Gulf regions open year-round',
          regionNote: 'One fish over 19" per vessel (or per person from shore). Big Bend 5/day; Panhandle, Tampa Bay, Sarasota Bay, Charlotte Harbor and Southwest 3/day.' }
      }
    },
    {
      key: 'tarpon', name: 'Tarpon', group: 'Inshore', guide: '/how-to-catch-tarpon-florida/',
      fwc: FWC + 'tarpon/',
      note: 'Catch-and-release only. Tarpon over 40" MUST stay in the water unless you hold a tarpon tag and are pursuing a state or world record. Keep the gills wet.',
      zones: {
        atlantic: { size: 'No harvest', bag: 'Catch and release only', season: { kind: 'closed' }, seasonText: 'No harvest at any time' },
        gulf: { size: 'No harvest', bag: 'Catch and release only', season: { kind: 'closed' }, seasonText: 'No harvest at any time' }
      }
    },
    {
      key: 'flounder', name: 'Flounder', group: 'Inshore', guide: '/how-to-catch-flounder-florida/',
      fwc: FWC + 'flounder/', verified: '2026-12-27',
      note: 'Covers Gulf, southern, summer and fringed flounder.',
      zones: {
        atlantic: { size: '14" total length', bag: '5 per person',
          season: { kind: 'closedWindows', w: [['10-15', '11-30']] }, seasonText: 'Closed Oct 15–Nov 30' },
        gulf: { size: '14" total length', bag: '5 per person',
          season: { kind: 'closedWindows', w: [['10-15', '11-30']] }, seasonText: 'Closed Oct 15–Nov 30' }
      }
    },
    {
      key: 'sheepshead', name: 'Sheepshead', group: 'Inshore', guide: '',
      fwc: FWC + 'sheepshead/', verified: '2026-12-27',
      note: '',
      zones: {
        atlantic: { size: '12" total length', bag: '8 per person', season: YEAR_ROUND,
          seasonText: 'Open year-round', regionNote: 'Vessel limit of 50 per trip applies during March and April.' },
        gulf: { size: '12" total length', bag: '8 per person', season: YEAR_ROUND,
          seasonText: 'Open year-round', regionNote: 'Vessel limit of 50 per trip applies during March and April.' }
      }
    },
    {
      key: 'pompano', name: 'Florida Pompano', group: 'Surf', guide: '/how-to-catch-pompano-florida/',
      fwc: FWC + 'permit/', verified: '2026-12-27',
      note: 'Hook and line only in state waters. No multiple hooks with natural bait; snatching prohibited.',
      zones: {
        atlantic: { size: '11" fork length', bag: '6 per person', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '11" fork length', bag: '6 per person', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'bluefish', name: 'Bluefish', group: 'Surf', guide: '/bluefish-spanish-mackerel-florida-surf/',
      fwc: FWC + 'bluefish/', verified: '2026-08-16',
      note: 'Legal gear includes hook and line, cast net, seine, gig and spear. The Atlantic bag limit was cut to 3 in 2020 after a federal assessment found the stock overfished.',
      zones: {
        atlantic: { size: '12" fork length', bag: '3 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'The 3-fish limit covers the Atlantic coast, Nassau through Miami-Dade. For-hire vessels are allowed 5 per person.' },
        gulf: { size: '12" fork length', bag: '10 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round' },
        keys: { size: '12" fork length', bag: '10 per person per day', season: YEAR_ROUND,
          seasonText: 'Open year-round',
          regionNote: 'Monroe County follows the Gulf rule, not the 3-fish Atlantic limit.' }
      }
    },
    {
      key: 'permit', name: 'Permit', group: 'Flats', guide: '/how-to-catch-permit-florida/',
      fwc: FWC + 'permit/',
      note: 'Hook and line only in state waters.',
      zones: {
        atlantic: { size: '11–22" fork length (slot); 1 over 22" allowed within the bag', bag: '2 per person',
          season: YEAR_ROUND, seasonText: 'Open year-round outside the Special Permit Zone',
          regionNote: 'No more than 2 fish over 22" per vessel.' },
        gulf: { size: '11–22" fork length (slot); 1 over 22" allowed within the bag', bag: '2 per person',
          season: YEAR_ROUND, seasonText: 'Open year-round outside the Special Permit Zone',
          regionNote: 'No more than 2 fish over 22" per vessel.' },
        keys: { size: '22" fork length minimum', bag: '1 per person, max 2 per vessel',
          season: { kind: 'closedWindows', w: [['04-01', '07-31']] },
          seasonText: 'Special Permit Zone closed Apr 1–Jul 31',
          regionNote: 'The Special Permit Zone covers waters south of Cape Florida and south of Cape Sable.' }
      }
    },
    {
      key: 'spanish-mackerel', name: 'Spanish Mackerel', group: 'Nearshore', guide: '/how-to-catch-spanish-mackerel-florida/',
      fwc: FWC + 'spanish-mackerel/', verified: '2026-08-16',
      note: 'Legal gear includes hook and line, cast net, beach or haul seine and spear.',
      zones: {
        atlantic: { size: '12" fork length', bag: '15 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '12" fork length', bag: '15 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'cobia', name: 'Cobia', group: 'Nearshore', guide: '/cobia-fishing-florida-guide/',
      fwc: FWC + 'cobia/', verified: '2026-12-27',
      note: '',
      zones: {
        atlantic: { size: '36" fork length', bag: '1 per person or 2 per vessel, whichever is less', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '36" fork length', bag: '1 per person or 2 per vessel, whichever is less', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'sailfish', name: 'Sailfish', group: 'Offshore', guide: '/how-to-catch-sailfish-florida/',
      fwc: FWC + 'billfish-tuna/', verified: '2026-09-23',
      note: 'A federal HMS Angling permit is required in federal waters (not in state waters). Any landed billfish must be reported to NOAA within 24 hours (800-894-5528 or hmspermits.noaa.gov). A sailfish you intend to release may NOT be taken out of the water if you are in federal waters, or in state waters holding a federal HMS permit.',
      zones: {
        atlantic: { size: '63" lower jaw to fork', bag: '1 billfish per person', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '63" lower jaw to fork', bag: '1 billfish per person', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'hogfish', name: 'Hogfish', group: 'Reef', guide: '/how-to-catch-hogfish-florida/',
      fwc: FWC + 'hogfish/', verified: '2026-12-27',
      note: 'The Atlantic rule covers the Keys and waters south of Cape Sable.',
      zones: {
        atlantic: { size: '16" fork length', bag: '1 per person',
          season: { kind: 'openWindows', w: [['05-01', '10-31']] }, seasonText: 'Open May 1–Oct 31' },
        keys: { size: '16" fork length', bag: '1 per person',
          season: { kind: 'openWindows', w: [['05-01', '10-31']] }, seasonText: 'Open May 1–Oct 31' },
        gulf: { size: '14" fork length', bag: '5 per person', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'mangrove-snapper', name: 'Mangrove (Gray) Snapper', group: 'Reef', guide: '/how-to-catch-mangrove-snapper-florida/',
      fwc: FWC + 'snappers/', aggregate: true,
      note: 'Counts inside the 10-snapper aggregate.',
      zones: {
        atlantic: { size: '10" total length', bag: '5 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '10" total length', bag: '5 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'yellowtail-snapper', name: 'Yellowtail Snapper', group: 'Reef', guide: '/how-to-catch-yellowtail-snapper-florida/',
      fwc: FWC + 'snappers/', aggregate: true,
      note: 'Counts inside the 10-snapper aggregate.',
      zones: {
        atlantic: { size: '12" total length', bag: 'Up to 10 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '12" total length', bag: 'Up to 10 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'mutton-snapper', name: 'Mutton Snapper', group: 'Reef', guide: '/how-to-catch-mutton-snapper-florida/',
      fwc: FWC + 'snappers/', aggregate: true,
      note: 'Counts inside the 10-snapper aggregate.',
      zones: {
        atlantic: { size: '18" total length', bag: '5 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '18" total length', bag: '5 per person (within the 10-snapper aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'lane-snapper', name: 'Lane Snapper', group: 'Reef', guide: '/florida-snapper-fishing-guide/',
      fwc: FWC + 'snappers/',
      note: 'Lane snapper sit OUTSIDE the 10-snapper aggregate.',
      zones: {
        atlantic: { size: '10" total length', bag: '20 per person (not in the aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '10" total length', bag: '20 per person (not in the aggregate)', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'red-snapper', name: 'Red Snapper', group: 'Reef', guide: '/florida-red-snapper-season-2026/',
      fwc: FWC + 'snappers/', aggregate: true, verified: '2026-12-27',
      note: 'Atlantic: FWC executive order 26-33 (Sept 22, 2026) sets a single 14-day season, Oct 9–22, in state AND federal waters — 1 fish per person, no minimum size, inside a 10-fish snapper-grouper aggregate. You must declare each trip in FWC\'s Atlantic Red Snapper Reporting System before leaving the dock and carry a copy of the EFP; undeclared trips may not keep red snapper. Outside that window Atlantic harvest is closed. Gulf dates are separate and move every year — check FWC before you run offshore.',
      zones: {
        atlantic: { size: 'No minimum size during the Oct 9–22 season', bag: '1 per person (declared trips only)',
          season: null, seasonText: 'Oct 9–22, 2026 only — state and federal waters; closed otherwise' },
        gulf: { size: '16" total length', bag: '2 per person (within the 10-snapper aggregate)',
          season: null, seasonText: 'Gulf 2026: daily Sep 1–Oct 4 and Oct 9–22, then weekends and holidays into Jan 4, 2027' }
      }
    },
    {
      key: 'gag-grouper', name: 'Gag Grouper', group: 'Reef', guide: '/florida-gag-grouper-season-2026/',
      fwc: FWC + 'groupers/', verified: '2026-12-27',
      note: 'Gulf allows 4 grouper total per person per day across species; Atlantic allows 3 grouper/tilefish.',
      zones: {
        gulf: { size: '24" total length', bag: '2 per person within the 4-grouper aggregate',
          season: { kind: 'openWindows', w: [['09-01', '09-30']] }, seasonText: 'Closed until Sep 1, 2027' },
        atlantic: { size: '24" total length', bag: '1 gag or black within the 3-grouper aggregate',
          season: { kind: 'openWindows', w: [['05-01', '08-01']] }, seasonText: 'Open May 1–Aug 1' }
      }
    },
    {
      key: 'red-grouper', name: 'Red Grouper', group: 'Reef', guide: '/how-to-catch-grouper-florida/',
      fwc: FWC + 'groupers/', verified: '2026-12-27',
      note: 'Atlantic red grouper is closed Jan 1–Apr 30 in all Atlantic state and federal waters, including all state waters off Monroe County on BOTH the Atlantic and Gulf sides. Federal waters carry additional seasonal and area closures — check FWC and NOAA before a federal-water trip.',
      zones: {
        gulf: { size: '20" total length', bag: '2 per person within the 4-grouper aggregate', season: YEAR_ROUND,
          seasonText: 'Gulf state waters open year-round',
          regionNote: 'Madison Swanson and Steamboat Lump are closed year-round; "The Edges" is closed Jan 1–Apr 30.' },
        atlantic: { size: '20" total length', bag: 'Up to 3 per person within the 3-grouper aggregate',
          season: { kind: 'openWindows', w: [['05-01', '12-31']] }, seasonText: 'Open May 1–Dec 31' }
      }
    },
    {
      key: 'black-grouper', name: 'Black Grouper', group: 'Reef', guide: '/how-to-catch-grouper-florida/',
      fwc: FWC + 'groupers/', verified: '2026-12-27',
      note: 'Atlantic black grouper is closed Jan 1–Apr 30 in all Atlantic state and federal waters, including all state waters off Monroe County on BOTH the Atlantic and Gulf sides. Atlantic vessel limit: 2 gag/black combined per vessel per day, and for-hire captain and crew may not retain.',
      zones: {
        gulf: { size: '24" total length', bag: '4 per person within the 4-grouper aggregate', season: YEAR_ROUND,
          seasonText: 'Gulf state waters open year-round',
          regionNote: 'Gulf FEDERAL waters are closed Jan 1–Jun 30. State waters (to 9 miles) stay open.' },
        atlantic: { size: '24" total length', bag: '1 gag or black within the 3-grouper aggregate',
          season: { kind: 'openWindows', w: [['05-01', '12-31']] }, seasonText: 'Open May 1–Dec 31' }
      }
    },
    {
      key: 'amberjack', name: 'Greater Amberjack', group: 'Reef', guide: '/how-to-catch-amberjack-florida/',
      fwc: FWC + 'amberjack/', verified: '2026-12-27',
      note: 'The two coasts run on completely different calendars. The Gulf season is set by executive order each year — the 2026 window was Sep 1–Oct 13 and FWC has not posted 2027 dates, so check before a Gulf trip rather than assuming it repeats.',
      zones: {
        gulf: { size: '34" fork length', bag: '1 per person',
          season: { kind: 'openWindows', w: [['09-01', '10-13']] },
          seasonText: 'Gulf 2026 season ran Sep 1–Oct 13; no 2027 dates posted' },
        atlantic: { size: '28" fork length', bag: '1 per person',
          season: { kind: 'closedWindows', w: [['04-01', '04-30']] },
          seasonText: 'Open Jan–Mar and May–Dec; closed all April' }
      }
    },
    {
      key: 'black-drum', name: 'Black Drum', group: 'Inshore', guide: '/how-to-catch-black-drum-florida/',
      fwc: FWC + 'black-drum/', verified: '2026-12-27',
      note: 'One statewide rule — no Gulf/Atlantic split. Legal gear: hook and line, cast net, seine, spear or gig. No multiple hooks with natural bait; snatching prohibited.',
      zones: {
        atlantic: { size: '14–24" slot (one over 24" allowed)', bag: '5 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '14–24" slot (one over 24" allowed)', bag: '5 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'tripletail', name: 'Tripletail', group: 'Inshore', guide: '/how-to-catch-tripletail-florida/',
      fwc: FWC + 'tripletail/', verified: '2026-12-27',
      note: 'Hook and line only — no nets, no spearing. State regulations apply in federal waters. No multiple hooks with natural bait; snatching prohibited.',
      zones: {
        atlantic: { size: '18" minimum', bag: '2 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' },
        gulf: { size: '18" minimum', bag: '2 per person per day', season: YEAR_ROUND, seasonText: 'Open year-round' }
      }
    },
    {
      key: 'scamp', name: 'Scamp Grouper', group: 'Reef', guide: '/how-to-catch-grouper-florida/',
      fwc: FWC + 'groupers/', verified: '2026-12-27',
      note: 'FWC executive order closes Gulf scamp and yellowmouth grouper Jan 1–Jun 30, 2027 in Gulf state waters excluding Monroe County, matching the new Gulf federal season.',
      zones: {
        gulf: { size: '16" total length', bag: 'Up to 4 per person within the 4-grouper aggregate',
          season: { kind: 'closedWindows', w: [['01-01', '06-30']] },
          seasonText: 'Closed Jan 1–Jun 30, 2027 (executive order)',
          regionNote: 'The closure excludes Monroe County state waters, which follow the Atlantic rules.' },
        atlantic: { size: '20" total length', bag: 'Up to 3 per person within the 3-grouper aggregate',
          season: { kind: 'openWindows', w: [['05-01', '12-31']] }, seasonText: 'Open May 1–Dec 31' }
      }
    }
  ];

  root.FBF_REGS = {
    verified: VERIFIED,
    species: SPECIES,
    zones: { gulf: 'Gulf Coast', atlantic: 'Atlantic Coast', keys: 'Florida Keys' },
    mmdd: mmdd,
    evaluate: evaluate
  };
})(window);


/* FBF Widget #04 — "Is it in season?" FWC size & bag limit checker.
 *
 * Pick a species and a coast; get open/closed status computed against today's
 * date, the slot or minimum size, the bag limit, and the regional caveats that
 * actually catch people out (redfish vessel limits, seatrout by region, the
 * snapper aggregate).
 *
 * Deliberately NOT presented as authoritative: every answer shows the date the
 * rule was verified and links straight to the FWC page for that species.
 * Regulations change mid-season and a wrong answer here costs someone a ticket.
 */
(function () {
  'use strict';

  var NAVY = '#0B2A3C', DEEP = '#0F3A50', BRASS = '#C9A24B', BONE = '#F4EFE6';
  var RULE = '#E0D6C4', INK = '#16232C', STEEL = '#7E909A';
  var OPEN = '#2F6B4F', SHUT = '#9B3A2E';

  var FONT = "'Source Serif 4',Georgia,serif";
  var LABEL = "'Cinzel',Georgia,serif";

  function el(tag, css, html) {
    var n = document.createElement(tag);
    if (css) n.setAttribute('style', css);
    if (html != null) n.innerHTML = html;
    return n;
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function render(mount) {
    var R = window.FBF_REGS;
    if (!R) return;

    var preset = (mount.getAttribute('data-species') || '').toLowerCase();

    // Optional data-zone preselects the coast. Without it the widget always
    // opened on Gulf, which is actively misleading on Atlantic/Keys content —
    // snook alone runs a 28-32" slot on the Atlantic vs 28-33" in the Gulf.
    // Absent or unrecognised falls back to 'gulf' so existing mounts are
    // unchanged.
    var ZONES = ['gulf', 'atlantic', 'keys'];
    var zonePreset = (mount.getAttribute('data-zone') || '').toLowerCase();
    if (ZONES.indexOf(zonePreset) === -1) { zonePreset = 'gulf'; }

    mount.setAttribute('style',
      'border:1px solid ' + RULE + ';border-top:3px solid ' + BRASS + ';background:' + BONE +
      ';border-radius:2px;padding:18px 18px 14px;margin:26px 0;font-family:' + FONT +
      ';color:' + INK + ';font-size:16px;line-height:1.55');

    mount.appendChild(el('div',
      'font-family:' + LABEL + ';font-weight:600;font-size:12px;letter-spacing:.16em;' +
      'text-transform:uppercase;color:' + STEEL + ';margin-bottom:4px', 'Before you keep it'));

    mount.appendChild(el('div',
      'font-family:' + FONT + ';font-weight:700;font-size:21px;color:' + NAVY + ';margin-bottom:12px',
      'Season &amp; Limit Checker'));

    // ---- controls
    var row = el('div', 'display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px');
    var selCss = 'flex:1;min-width:150px;padding:9px 10px;border:1px solid ' + RULE +
      ';border-radius:2px;background:#fff;font-family:' + FONT + ';font-size:15px;color:' + INK;

    var sp = el('select', selCss);
    var groups = {}, order = [];
    R.species.forEach(function (s) {
      if (!groups[s.group]) { groups[s.group] = []; order.push(s.group); }
      groups[s.group].push(s);
    });
    order.forEach(function (g) {
      var og = document.createElement('optgroup');
      og.label = g;
      groups[g].forEach(function (s) {
        var o = document.createElement('option');
        o.value = s.key; o.textContent = s.name;
        if (s.key === preset) o.selected = true;
        og.appendChild(o);
      });
      sp.appendChild(og);
    });

    var zn = el('select', selCss);
    ZONES.forEach(function (z) {
      var o = document.createElement('option');
      o.value = z; o.textContent = R.zones[z];
      if (z === zonePreset) { o.selected = true; }
      zn.appendChild(o);
    });

    row.appendChild(sp); row.appendChild(zn);
    mount.appendChild(row);

    var out = el('div', '');
    mount.appendChild(out);

    // ---- footer
    var foot = el('div',
      'margin-top:14px;padding-top:10px;border-top:1px solid ' + RULE +
      ';font-size:12.5px;color:' + STEEL + ';line-height:1.5');
    // A species checked more recently than the dataset as a whole carries its own
    // date, so the footer never claims a check that did not happen.
    function setFoot(when) {
      foot.innerHTML = 'Rules checked <b style="color:' + DEEP + '">' + esc(when) +
        '</b>. Regulations change, sometimes mid-season &mdash; always confirm on ' +
        '<a href="https://myfwc.com/fishing/saltwater/recreational/" target="_blank" rel="noopener" ' +
        'style="color:' + DEEP + ';font-weight:600">MyFWC.com</a> before you keep a fish. ' +
        'This tool is a fast reference, not a legal authority.';
    }
    setFoot(R.verified);
    mount.appendChild(foot);

    function draw() {
      var s = null, i;
      for (i = 0; i < R.species.length; i++) { if (R.species[i].key === sp.value) { s = R.species[i]; break; } }
      if (!s) return;
      setFoot(s.verified || R.verified);

      // some species have no distinct Keys rule — fall back to Atlantic
      var zoneKey = zn.value;
      var z = s.zones[zoneKey] || (zoneKey === 'keys' ? s.zones.atlantic : null);
      var fellBack = !s.zones[zoneKey] && !!z;

      out.innerHTML = '';
      if (!z) {
        out.appendChild(el('div', 'padding:12px 0;color:' + STEEL,
          'No separate rule listed for that coast &mdash; check FWC.'));
        return;
      }

      var st = R.evaluate(z.season, R.mmdd(new Date()));
      var col = st.open === true ? OPEN : (st.open === false ? SHUT : STEEL);

      var head = el('div',
        'display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px');
      head.appendChild(el('span',
        'font-family:' + LABEL + ';font-weight:600;font-size:12px;letter-spacing:.12em;' +
        'text-transform:uppercase;color:#fff;background:' + col +
        ';padding:4px 10px;border-radius:2px', esc(st.label)));
      head.appendChild(el('span',
        'font-family:' + FONT + ';font-weight:700;font-size:17px;color:' + NAVY,
        esc(s.name)));
      out.appendChild(head);

      function line(k, v) {
        var d = el('div', 'display:flex;gap:10px;padding:7px 0;border-bottom:1px solid ' + RULE);
        d.appendChild(el('div',
          'flex:0 0 96px;font-family:' + LABEL + ';font-weight:600;font-size:11px;' +
          'letter-spacing:.1em;text-transform:uppercase;color:' + STEEL + ';padding-top:3px', k));
        d.appendChild(el('div', 'flex:1;font-size:15.5px', v));
        return d;
      }

      out.appendChild(line('Size', esc(z.size)));
      out.appendChild(line('Bag', esc(z.bag)));
      out.appendChild(line('Season', esc(z.seasonText)));

      if (z.regionNote) {
        out.appendChild(el('div',
          'margin-top:10px;padding:9px 11px;background:#fff;border-left:3px solid ' + BRASS +
          ';font-size:14px;line-height:1.5',
          '<b style="color:' + NAVY + '">Watch out:</b> ' + esc(z.regionNote)));
      }
      if (s.note) {
        out.appendChild(el('div',
          'margin-top:8px;font-size:13.5px;color:' + DEEP + ';line-height:1.5', esc(s.note)));
      }
      if (fellBack) {
        out.appendChild(el('div',
          'margin-top:8px;font-size:13px;color:' + STEEL + ';font-style:italic',
          'The Keys follow the Atlantic rule for this species.'));
      }

      var links = el('div', 'margin-top:12px;display:flex;gap:14px;flex-wrap:wrap;font-size:13.5px');
      if (s.guide) {
        links.appendChild(el('a', 'color:' + DEEP + ';font-weight:600', 'Full guide &rarr;'))
          .setAttribute('href', s.guide);
      }
      var a = el('a', 'color:' + DEEP + ';font-weight:600', 'FWC rule page &rarr;');
      a.setAttribute('href', s.fwc); a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener');
      links.appendChild(a);
      out.appendChild(links);
    }

    sp.addEventListener('change', draw);
    zn.addEventListener('change', draw);
    draw();
  }

  function init() {
    var nodes = document.querySelectorAll('[data-fbf-regs]');
    for (var i = 0; i < nodes.length; i++) {
      if (!nodes[i].getAttribute('data-fbf-done')) {
        nodes[i].setAttribute('data-fbf-done', '1');
        render(nodes[i]);
      }
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
