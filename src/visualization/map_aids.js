// North arrow and scale bar for the canvas maps. Inserted into a template at /*__MAP_AIDS__*/.
// Both maps project lon/lat to "map units": x = (lon - lon0) * cos(lat0), y = lat - lat0, i.e.
// degrees of latitude, and one degree of latitude is about 111.32 km.
const KM_PER_UNIT = 111.32;
const NICE_KM = [1, 2, 5, 10, 20, 25, 50, 100];

// northX, northY: screen direction of north at ground level (any length).
// pxPerKm: screen pixels per km for a horizontal line on the ground. On these maps the
// screen-horizontal direction is never foreshortened by tilt, so the bar is exact across
// the screen; distances that run up the screen look shorter because the map is tilted.
function drawMapAids(ctx, northX, northY, pxPerKm, anchorId) {
  const anchor = document.getElementById(anchorId);
  const base = anchor && anchor.offsetParent ? anchor.offsetTop - 14 : ctx.canvas.clientHeight - 16;
  const x0 = 18, cx = x0 + 22, cy = base - 24;
  ctx.save();
  // north arrow: a dial whose needle points north
  ctx.fillStyle = "rgba(8,16,28,.75)";
  ctx.strokeStyle = "rgba(255,255,255,.35)";
  ctx.lineWidth = 1;
  ctx.beginPath(); ctx.arc(cx, cy, 21, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
  const len = Math.hypot(northX, northY) || 1, ux = northX / len, uy = northY / len, px = -uy, py = ux;
  ctx.fillStyle = "#ffffff";
  ctx.beginPath(); ctx.moveTo(cx + ux * 15, cy + uy * 15); ctx.lineTo(cx + px * 5, cy + py * 5);
  ctx.lineTo(cx - px * 5, cy - py * 5); ctx.closePath(); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,.35)";
  ctx.beginPath(); ctx.moveTo(cx - ux * 15, cy - uy * 15); ctx.lineTo(cx + px * 5, cy + py * 5);
  ctx.lineTo(cx - px * 5, cy - py * 5); ctx.closePath(); ctx.fill();
  ctx.font = "bold 10px system-ui"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillStyle = "#ffd166";
  ctx.fillText("N", cx + ux * 30, cy + uy * 30);
  // scale bar: the largest round distance that fits in about 130 px
  let km = NICE_KM[0];
  for (const k of NICE_KM) if (k * pxPerKm <= 130) km = k;
  const w = km * pxPerKm, bx = x0 + 60, by = cy + 7;
  const miles = km * 0.621371;
  const text = `${km} km (${miles < 10 ? miles.toFixed(1) : Math.round(miles)} mi)`;
  ctx.font = "11px system-ui";
  const box = Math.max(w, ctx.measureText(text).width) + 16, left = bx - 8;
  ctx.fillStyle = "rgba(8,16,28,.75)";
  ctx.beginPath(); ctx.roundRect(left, cy - 18, box, 34, 6); ctx.fill();
  ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(bx, by - 5); ctx.lineTo(bx, by); ctx.lineTo(bx + w, by); ctx.lineTo(bx + w, by - 5); ctx.stroke();
  ctx.fillStyle = "#ffffff"; ctx.font = "11px system-ui"; ctx.textBaseline = "alphabetic"; ctx.textAlign = "left";
  ctx.fillText(text, bx, by - 9);
  ctx.restore();
}
