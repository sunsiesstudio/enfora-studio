/* Undone: the stay shared by the invitation and the guest portal. Lives in this browser only. */
window.Stay = (function () {
  'use strict';
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var iso = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var par = function (s) { var q = s.split('-').map(Number); return new Date(q[0], q[1] - 1, q[2]); };
  var add = function (d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; };
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var ROOMS = {
    Button: { p: 160, max: 2, img: 'img/room.webp', t: 'Rooms 1 to 4, on the ground floor by the reeds.', f: ['Double bed', 'Lake view', 'Walk-in shower'] },
    Ribbon: { p: 210, max: 2, img: 'img/wide.webp', t: 'Rooms 5 to 8, on the ground floor, with the widest window.', f: ['King-size bed', 'Lake view from the bed', 'Walk-in shower'] },
    Bow: { p: 290, max: 4, img: 'img/top.webp', t: 'Room 9, upstairs, with two windows full of lake.', f: ['King-size bed and sofa bed', 'Sitting area', 'Walk-in shower'] }
  };
  var X = {
    tray: { n: 'Champagne and cheese', p: 55, img: 'img/tray.webp', t: 'On a silver tray, in your room.', d: '6 pm, champagne and cheese in your room' },
    supper: { n: 'Supper for two', p: 70, img: 'img/food.webp', t: 'In the restaurant, Thursday to Sunday.', d: '7 pm, supper in the restaurant' },
    picnic: { n: 'Picnic for the boat', p: 38, img: 'img/row.webp', t: 'Sandwiches, soup in a flask and something sweet.', d: '12 noon, your picnic is in the boat' },
    late: { n: 'Late check-out', p: 30, img: 'img/bow.webp', t: 'Keep the room until 2 pm.', d: '' }
  };
  var s = null;
  try { s = JSON.parse(localStorage.getItem('undone-stay') || 'null'); } catch (e) {}
  if (s) s.room = { Small: 'Button', Lake: 'Ribbon', Top: 'Bow' }[s.room] || s.room;
  if (!s || !s.i || !s.o || !ROOMS[s.room] || par(s.i) < today) s = { i: iso(add(today, 24)), o: iso(add(today, 27)), g: 2, k: 0, dog: false, room: 'Ribbon', xs: { supper: true }, name: 'Katie', name2: 'Tom', demo: true };
  if (s.demo) s.name = 'Katie';
  s.xs = s.xs || {};
  return {
    s: s, ROOMS: ROOMS, X: X, iso: iso, par: par, add: add, today: today,
    save: function () { try { localStorage.setItem('undone-stay', JSON.stringify(s)); } catch (e) {} },
    nights: function () { return Math.round((par(s.o) - par(s.i)) / 864e5); },
    gbp: function (n) { return '£' + n.toLocaleString('en-GB'); },
    fmt: function (v, o) { return (typeof v === 'string' ? par(v) : v).toLocaleDateString('en-GB', o || { day: 'numeric', month: 'long' }); },
    who: function () { return s.name2 ? s.name + ' and ' + s.name2 : s.name; },
    ref: function () { return 'UND-' + s.i.slice(2).replace(/-/g, ''); },
    total: function () { var n = this.nights(); return ROOMS[s.room].p * n + (Number(s.dog) || 0) * 15 * n + Object.keys(X).reduce(function (a, k) { return a + (s.xs[k] ? X[k].p : 0); }, 0); },
    esc: function (t) { return String(t).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  };
})();
