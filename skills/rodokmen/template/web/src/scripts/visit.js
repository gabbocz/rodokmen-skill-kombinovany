// What Co přibylo gained since this device was last here, kept in localStorage "ft-visit" and nowhere else. Inlined
// into the page as text (NewsSince.astro, NovinkyView.astro) so it runs before the first paint; no imports, no exports.
// A mark is a day row: [date, memories, photos and documents, animated photos, people], so what is added later the
// same day still counts. Notes written by template 1.16.0 and older hold only the date.
var ftVisit = (function () {
  var KEY = 'ft-visit', GAP = 6 * 36e5;
  var mark = function (m) { return typeof m === 'string' && m ? [m] : Array.isArray(m) && m[0] ? m : null; };
  var load = function () { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } };
  var save = function (note) { try { localStorage.setItem(KEY, JSON.stringify(note)); } catch (e) {} };
  // A new visit starts when the home page was last seen over six hours ago; until then, reloading it or coming back
  // from other pages keeps counting from the same point, so the line does not vanish while being read.
  var next = function (old, days, now) {
    var seen = old && mark(old.seen);
    if (!seen) return read(days, now);
    return { at: now, since: now - old.at > GAP ? seen : mark(old.since) || seen, seen: days[0] };
  };
  var read = function (days, now) { return { at: now, since: days[0], seen: days[0] }; };
  // An old note cannot say how much of the newest day was seen, so that day is told once more rather than missed.
  var gained = function (since, days) {
    return days[0].slice(1).map(function (_, i) {
      return days.reduce(function (sum, day, d) {
        if (day[0] < since[0]) return sum;
        var had = day[0] > since[0] ? 0 : since.length > 1 ? since[i + 1] : d ? day[i + 1] : 0;
        return sum + Math.max(0, day[i + 1] - had);
      }, 0);
    });
  };
  return { load: load, save: save, next: next, read: read, gained: gained };
})();
