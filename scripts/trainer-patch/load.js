// Читає датасети маршрутів із переформатованого бандла (pretty.js поруч)
const fs = require("fs")
const L = fs.readFileSync(__dirname + "/pretty.js", "utf8").split("\n")
const ds = {}
for (const n of [16212, 18266, 18267, 18268, 18269, 18270]) {
  const line = L[n]
  const o = (0, eval)("(" + line.slice(line.indexOf("{")).replace(/;\s*$/, "") + ")")
  ds[o.id] = o
}
module.exports = ds
