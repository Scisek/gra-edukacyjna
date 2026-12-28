import { access, readFile } from "node:fs/promises";
import { countries } from "../js/data/countries.js";
import { words } from "../js/data/spelling.js";
import { makeFlagQuestion, makeCapitalQuestion, makeCountryQuestion, geographyExamLevels, geographyLevels } from "../js/modules/geography.js";
import { makeSpellingQuestion, spellingExamLevels, spellingLevels } from "../js/modules/spelling.js";
import { makeMathQuestion, mathExamLevels, mathLevels } from "../js/modules/math.js";
import { subjects } from "../js/registry.js";
import { COLLECTIONS } from "../js/data/breeds.js";
import { roundXp, settleXp, xpToNext } from "../js/xp.js";
import { cities, VOIVODESHIPS } from "../js/data/poland.js";
import { MAP_BOX, project, regionAt } from "../js/data/poland-map.js";
import { cityPool } from "../js/modules/poland.js";
import { presentLevel } from "../js/audience.js";
import { natureItems } from "../js/data/nature.js";
import { natureCredits } from "../js/data/nature-credits.js";
import { makeNatureQuestion, natureExamLevels, natureLevels, natureModules } from "../js/modules/nature.js";

const errors = [];
const fail = (message) => errors.push(message);

const letters = "a-ząćęłńóśźżA-ZĄĆĘŁŃÓŚŹŻ";

function leaks(meaning, word) {
  const source = meaning.toLocaleLowerCase("pl");
  const needle = word.toLocaleLowerCase("pl");
  if (needle.length <= 3) {
    const escaped = needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return new RegExp(`(?:^|[^${letters}])${escaped}(?:$|[^${letters}])`, "i").test(source);
  }
  return source.includes(needle);
}

const english = ["Washington", "London", "Beijing", "Moscow", "Vienna", "Warsaw", "Prague", "Rome", "Paris", "Istanbul", "Athens", "Lisbon", "Brussels", "Copenhagen", "Stockholm", "Cairo", "Tokyo", "Seoul", "Havana", "Sydney", "Toronto", "Mexico"];

const codes = new Set();
const capitals = new Map();
for (const country of countries) {
  if (codes.has(country.code)) fail(`powtórzony kod ${country.code}`);
  codes.add(country.code);
  if (!country.name || !country.capital) fail(`pusta nazwa ${country.code}`);
  if (![1, 2, 3, 4].includes(country.band)) fail(`zły band ${country.code}`);
  if (!country.continent || !country.fact || !country.area || !country.population) fail(`brak karty kraju ${country.code}`);
  const previous = capitals.get(country.capital);
  if (previous) fail(`ta sama stolica: ${country.capital} (${previous}, ${country.code})`);
  capitals.set(country.capital, country.code);
  for (const word of english) {
    if (country.name.includes(word) || country.capital.includes(word)) fail(`angielska nazwa przy ${country.code}: ${word}`);
  }
  try {
    await access(`assets/flags/${country.code}.svg`);
    const svg = await readFile(`assets/flags/${country.code}.svg`, "utf8");
    if (!svg.includes("<svg")) fail(`zła flaga ${country.code}`);
  } catch {
    fail(`brak flagi ${country.code}`);
  }
}

const ids = new Set();
for (const word of words) {
  if (ids.has(word.id)) fail(`powtórzone słowo ${word.id}`);
  ids.add(word.id);
  if (`${word.before}${word.missing}${word.after}` !== word.word) fail(`${word.id}: luka nie składa słowa`);
  if (!word.options.includes(word.missing)) fail(`${word.id}: brak poprawnej luki`);
  if (new Set(word.options).size !== word.options.length || word.options.length < 2) fail(`${word.id}: złe opcje`);
  if (leaks(word.meaning, word.word)) fail(`${word.id}: znaczenie zawiera słowo`);
  if (!word.hint || !word.meaning) fail(`${word.id}: pusta podpowiedź lub znaczenie`);
}

if (words.length < 250) fail(`za mało słów: ${words.length}`);
for (const level of [...spellingLevels(), ...spellingExamLevels()]) {
  const pool = words.filter((word) => (level.mix ? word.band <= level.band : word.band === level.band) && word.rank <= level.rank);
  if (pool.length < level.questions) fail(`za mała pula ortografii ${level.id}: ${pool.length}`);
}

function checkQuestion(question, level) {
  if (!question.options.some((option) => option.id === question.correctId)) fail(`brak poprawnej opcji: ${question.review}`);
  if (new Set(question.options.map((option) => option.id)).size !== question.options.length) fail(`powtórzone opcje: ${question.review}`);
  if (question.options.length !== level.options) fail(`zła liczba opcji (${question.options.length}) dla ${question.review}`);
}

for (const level of [...geographyLevels(), ...geographyExamLevels()]) {
  const pool = countries.filter(level.where);
  if (pool.length < Math.max(level.questions, level.options)) fail(`za mała pula geografii ${level.id}: ${pool.length}`);
  for (const make of [makeFlagQuestion, makeCapitalQuestion, makeCountryQuestion]) {
    const used = new Set();
    for (let index = 0; index < Math.min(3, level.questions); index += 1) checkQuestion(make(level, used), level);
  }
}

for (const level of spellingLevels()) {
  const used = new Set();
  for (let index = 0; index < level.questions; index += 1) checkQuestion(makeSpellingQuestion(level, used), level);
}

const signs = { dodawanie: "+", odejmowanie: "−", mnozenie: "×", dzielenie: "÷" };
for (const kind of Object.keys(signs)) {
  for (const level of mathLevels(kind)) {
    const used = new Set();
    for (let index = 0; index < 12; index += 1) {
      const question = makeMathQuestion(kind, level, used);
      checkQuestion(question, level);
      const match = question.figure.text.match(/^(\d+) (.+) (\d+)$/);
      if (!match || match[2] !== signs[kind]) fail(`zły zapis działania: ${question.figure.text}`);
      const a = Number(match[1]);
      const b = Number(match[3]);
      const result = Number(question.correctId);
      if (kind === "dodawanie" && (a + b !== result || result > level.max || result < 0)) fail(`złe dodawanie ${question.figure.text}`);
      if (kind === "odejmowanie" && (a - b !== result || result < 0 || a > level.max)) fail(`złe odejmowanie ${question.figure.text}`);
      if (kind === "mnozenie" && a * b !== result) fail(`złe mnożenie ${question.figure.text}`);
      if (kind === "dzielenie" && (b === 0 || a % b !== 0 || a / b !== result)) fail(`złe dzielenie ${question.figure.text}`);
      if (kind === "mnozenie" && !level.big && (a > level.tableMax || b > level.tableMax)) fail(`mnożenie poza tabliczką ${question.figure.text}`);
      if (kind === "mnozenie" && level.big && (a < level.bigMin || a > level.bigMax)) fail(`mnożenie mistrz ${question.figure.text}`);
    }
  }
}
if (mathExamLevels().length !== 12) fail("egzamin matematyki nie ma 12 podpoziomów");

if (cities.length < 150) fail(`za mało miast: ${cities.length}`);
const easyCities = cityPool({ tier: 1, step: 1 }).map((city) => city.name).sort();
const expectedEasy = ["Gdańsk", "Kraków", "Łódź", "Poznań", "Szczecin", "Warszawa", "Wrocław"].sort();
if (easyCities.join("|") !== expectedEasy.join("|")) fail(`łatwe miasta: ${easyCities.join(", ")}`);
if (VOIVODESHIPS.length !== 16) fail("zła liczba województw");
const kuj = VOIVODESHIPS.find((item) => item.id === "kujawsko-pomorskie");
const lub = VOIVODESHIPS.find((item) => item.id === "lubuskie");
if (kuj.seat !== "Bydgoszcz" || kuj.assembly !== "Toruń") fail("stolice kujawsko-pomorskie");
if (lub.seat !== "Gorzów Wielkopolski" || lub.assembly !== "Zielona Góra") fail("stolice lubuskie");
for (let n = 1; n < 12; n += 1) {
  if (xpToNext(n + 1) <= xpToNext(n)) fail(`XP nie rośnie: ${n}`);
}
const over = { playerLevel: 4, xp: 200, avatar: "kot", breeds: { kot: [] } };
settleXp(over);
if (over.playerLevel < 5 || over.xp >= xpToNext(over.playerLevel)) fail(`nadmiar XP nie awansuje: poziom ${over.playerLevel}, ${over.xp}`);
const starter = { playerLevel: 1, xp: 0, avatar: "kot", breeds: {} };
settleXp(starter);
if (starter.breeds.kot?.length !== 1) fail("poziom 1 powinien odsłonić pierwszą kartę");
const finished = { playerLevel: 16, xp: xpToNext(16), avatar: "kot", breeds: { kot: [] } };
settleXp(finished);
if (finished.breeds.kot.length !== 16) fail(`kolekcja po szesnastu: ${finished.breeds.kot.length}`);
if (finished.playerLevel < 17) fail("po pełnej kolekcji poziom ma rosnąć dalej");
const adultLevel = presentLevel({ audience: "dorosly" }, { tier: 1, step: 1, band: 1, min: 0, max: 10, options: 3, questions: 5 }, "matematyka");
for (let i = 0; i < 20; i += 1) {
  const question = makeMathQuestion("dodawanie", adultLevel, new Set());
  const result = Number(question.correctId);
  if (result < 30) fail(`dorosły dodaje za mało: ${question.figure.text}`);
}
const kidBlocked = presentLevel({ test: true, audience: "dorosly" }, { tier: 1, detail: "dziecko" }, "matematyka");
if (kidBlocked.detail !== "dziecko") fail("Rodzic nie powinien dostawać trudniejszej matematyki");

const easyXp = roundXp({ tier: 1, step: 1 }, 2);
const hardXp = roundXp({ tier: 4, step: 1 }, 2);
if (hardXp < easyXp * 8 || hardXp > easyXp * 12) fail(`mnożnik XP ${hardXp}/${easyXp}`);
for (const collection of Object.values(COLLECTIONS)) {
  if (collection.breeds.length !== 16 || collection.badges.length !== 4) fail(`kolekcja ${collection.id}`);
  for (const breed of collection.breeds) {
    if (!breed.origin || !breed.character || !breed.fact || !breed.size) fail(`niepełna rasa ${breed.id}`);
    try {
      await access(`assets/photos/${collection.id}-${breed.id}.webp`);
    } catch {
      fail(`brak rysunku ${collection.id}-${breed.id}`);
    }
  }
}

const subjectIds = new Set();
for (const subject of subjects) {
  if (subjectIds.has(subject.id)) fail(`powtórzony przedmiot ${subject.id}`);
  subjectIds.add(subject.id);
  if (subject.status === "ready" && !subject.modules?.some((module) => module.status !== "soon")) {
    fail(`${subject.id} nie ma żadnego modułu`);
  }
}

const adultEasy = presentLevel({ audience: "dorosly" }, geographyLevels()[0], "geografia-panstwa");
if (adultEasy.options !== 3 || adultEasy.band !== 1) fail("dorosły łatwy geo nie jest łagodny");
for (let i = 0; i < 25; i += 1) {
  const question = makeFlagQuestion(adultEasy, new Set());
  const country = countries.find((item) => item.id === question.correctId);
  if (!country || country.band !== 1) fail(`dorosły łatwy wylosował ${country?.name}`);
  if (question.options.length !== 3) fail("dorosły łatwy geo nie ma 3 odpowiedzi");
}
const adultMaster = presentLevel({ audience: "dorosly" }, geographyLevels().find((level) => level.tier === 4), "geografia-panstwa");
if (adultMaster.options !== 4 || !adultMaster.seconds) fail("dorosły mistrz geo nie jest trudniejszy");
const adultPoland = presentLevel({ audience: "dorosly" }, { tier: 1, step: 1, band: 1 }, "geografia-polska");
const bigCities = cityPool(adultPoland);
if (!bigCities.length || bigCities.some((city) => city.pop < 180000)) fail("dorosła łatwa Polska nie zaczyna od dużych miast");
const adultPolandHard = presentLevel({ audience: "dorosly" }, { tier: 4, step: 1, band: 4 }, "geografia-polska");
const smallCities = cityPool(adultPolandHard);
if (!smallCities.length || smallCities.some((city) => city.pop >= 120000)) fail("dorosły mistrz Polski nie schodzi do małych miast");
if (!COLLECTIONS.kot.menu || COLLECTIONS.genealog.menu !== "Kolekcja genealoga") fail("zła nazwa kolekcji");
if (COLLECTIONS.kwiat?.menu !== "Kolekcja kwiatów" || COLLECTIONS.owoc?.menu !== "Kolekcja owoców") fail("brak kolekcji kwiatów albo owoców");
if (COLLECTIONS.kwiat.breeds[0].id !== "stokrotka" || COLLECTIONS.owoc.breeds[0].id !== "jablko") fail("zła kolejność nowych kolekcji");
if (countries.length !== 197 || countries.some((country) => !country.capital)) fail("brak stolicy");
const mapAspect = MAP_BOX.width / MAP_BOX.height;
if (mapAspect < 1.04 || mapAspect > 1.08) fail(`mapa ma złe proporcje ${mapAspect.toFixed(3)}`);
function kmBetween(a, b) {
  const rad = Math.PI / 180;
  const dLat = (b.lat - a.lat) * rad;
  const dLon = (b.lon - a.lon) * rad;
  const h = Math.sin(dLat / 2) ** 2
    + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(dLon / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.min(1, Math.sqrt(h)));
}
const city = (name) => cities.find((item) => item.name === name);
const warsawKrakow = kmBetween(city("Warszawa"), city("Kraków"));
const szczecinRzeszow = kmBetween(city("Szczecin"), city("Rzeszów"));
if (warsawKrakow < 230 || warsawKrakow > 280) fail(`Warszawa–Kraków ${Math.round(warsawKrakow)} km`);
if (szczecinRzeszow < 600 || szczecinRzeszow > 680) fail(`Szczecin–Rzeszów ${Math.round(szczecinRzeszow)} km`);
for (const name of ["Warszawa", "Kraków", "Szczecin", "Rzeszów"]) {
  const item = city(name);
  const spot = project(item.lon, item.lat);
  if (regionAt(spot.x, spot.y) !== item.voi) fail(`${name} wypadło poza województwo`);
}

const natureIds = new Set();
const natureNames = new Set();
const trivialNames = new Set(["pies", "kot", "koń", "krowa", "jabłko", "banan", "świnia", "kura", "owca", "koza"]);
for (const item of natureItems) {
  if (natureIds.has(item.id)) fail(`powtórzony gatunek ${item.id}`);
  natureIds.add(item.id);
  const nameKey = `${item.module}:${item.name}`;
  if (natureNames.has(nameKey)) fail(`powtórzona nazwa ${nameKey}`);
  natureNames.add(nameKey);
  if (trivialNames.has(item.name)) fail(`zbyt oczywista nazwa ${item.name}`);
  if (!item.fact || !item.where || !item.group || !item.photo) fail(`niepełna karta ${item.id}`);
  if (![1, 2, 3, 4].includes(item.band)) fail(`zły band ${item.id}`);
  try {
    await access(item.photo);
  } catch {
    fail(`brak zdjęcia ${item.photo}`);
  }
}
for (const needed of ["labrador", "kon-arabski", "kon-huculski", "krowa-holsztynska", "jablko-granny", "banan-cavendish"]) {
  if (!natureIds.has(needed)) fail(`brak rasy albo odmiany ${needed}`);
}
for (const moduleId of natureModules()) {
  const count = natureItems.filter((item) => item.module === moduleId).length;
  const min = moduleId === "zwierzeta" ? 100 : 30;
  if (count < min) fail(`za mało w module ${moduleId}: ${count}`);
  for (const band of [1, 2, 3, 4]) {
    const bandCount = natureItems.filter((item) => item.module === moduleId && item.band === band).length;
    if (bandCount < 6) fail(`za mało ${moduleId} na poziomie ${band}: ${bandCount}`);
  }
}
if (natureCredits.length !== natureItems.length) fail(`kredyty ${natureCredits.length} != gatunki ${natureItems.length}`);
for (const credit of natureCredits) {
  if (!credit.author || !credit.license || !credit.source || !credit.change) fail(`niepełny kredyt ${credit.id}`);
}
for (const moduleId of [...natureModules(), "mix"]) {
  const levels = moduleId === "mix" ? natureExamLevels() : natureLevels(moduleId);
  for (const level of levels) {
    const pool = natureItems.filter((item) => (moduleId === "mix" || item.module === moduleId) && level.where(item));
    if (pool.length < Math.max(level.questions, level.options)) fail(`za mała pula ${moduleId} ${level.id}: ${pool.length}`);
    const used = new Set();
    const directions = new Set();
    for (let index = 0; index < level.questions; index += 1) {
      const question = makeNatureQuestion(moduleId, level, used);
      checkQuestion(question, level);
      directions.add(question.choiceStyle === "photo" ? "name" : "photo");
      const answer = natureItems.find((item) => item.id === question.correctId);
      if (!answer) fail(`brak odpowiedzi ${question.correctId}`);
      for (const option of question.options) {
        const other = natureItems.find((item) => item.id === option.id);
        if (!other || other.module !== answer.module) fail(`dystraktor spoza modułu ${question.review}`);
      }
      if (question.choiceStyle === "photo" && question.options.some((option) => !option.image)) {
        fail(`brak zdjęcia w opcji ${question.review}`);
      }
    }
    if (directions.size < 2) fail(`jeden kierunek pytań w ${moduleId} ${level.id}`);
  }
}
const adultNature = presentLevel({ audience: "dorosly" }, natureLevels("zwierzeta")[0], "przyroda");
if (adultNature.options !== 3 || adultNature.band !== 1) fail("dorosły łatwy przyroda nie jest łagodny");

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}
console.log(`OK kraje=${countries.length} słowa=${words.length} przyroda=${natureItems.length} przedmioty=${subjects.length}`);
