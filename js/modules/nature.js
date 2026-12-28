import { natureById, natureItems } from "../data/nature.js";
import { recallWeight, shuffle, weightedPick } from "../util.js";

const MODULES = ["zwierzeta", "drzewa", "kwiaty", "warzywa", "owoce"];

const PROMPTS = {
  zwierzeta: { photo: "Jak nazywa się to zwierzę?", name: "Które zdjęcie pokazuje to zwierzę?" },
  drzewa: { photo: "Jak nazywa się to drzewo?", name: "Które zdjęcie pokazuje to drzewo?" },
  kwiaty: { photo: "Jak nazywa się ten kwiat?", name: "Które zdjęcie pokazuje ten kwiat?" },
  warzywa: { photo: "Jak nazywa się to warzywo?", name: "Które zdjęcie pokazuje to warzywo?" },
  owoce: { photo: "Jak nazywa się ten owoc?", name: "Które zdjęcie pokazuje ten owoc?" },
};

function poolFor(level, moduleId) {
  const source = moduleId === "mix"
    ? natureItems
    : natureItems.filter((item) => item.module === moduleId);
  if (level.training) return source;
  if (level.where) return source.filter(level.where);
  return source.filter((item) => item.band <= level.band);
}

function chooseAnswer(source, used, level, memory) {
  let bag = source.filter((item) => !used.has(item.id));
  if (!bag.length) bag = source;
  if (!level.training && level.band >= 4) {
    const rare = bag.filter((item) => item.band >= 3);
    if (rare.length && Math.random() < 0.7) bag = rare;
  }
  return weightedPick(bag, (item) => recallWeight(memory?.[`nature:${item.id}`]));
}

function distractors(source, answer, count, preferLike) {
  const others = source.filter((item) => item.id !== answer.id && item.module === answer.module);
  const sameLike = answer.like
    ? shuffle(others.filter((item) => item.like === answer.like))
    : [];
  const sameBand = shuffle(others.filter((item) => item.band === answer.band && !sameLike.includes(item)));
  const rest = shuffle(others.filter((item) => !sameLike.includes(item) && !sameBand.includes(item)));
  return sameLike.concat(sameBand, rest).slice(0, count);
}

function promptFor(item, direction) {
  const pack = PROMPTS[item.module] || PROMPTS.zwierzeta;
  if (item.module === "drzewa" && item.group === "krzew") {
    return direction === "photo" ? "Jak nazywa się ten krzew?" : "Które zdjęcie pokazuje ten krzew?";
  }
  return direction === "photo" ? pack.photo : pack.name;
}

export function makeNatureQuestion(moduleId, level, used, memory) {
  const source = poolFor(level, moduleId);
  const answer = chooseAnswer(source, used, level, memory);
  used.add(answer.id);
  const wrongs = distractors(source, answer, level.options - 1, level.preferLike || level.band >= 4);
  const direction = used.size % 2 === 1 ? "photo" : "name";
  const picked = shuffle([answer, ...wrongs]);
  const base = {
    key: `nature:${answer.id}`,
    correctId: answer.id,
    correctLabel: answer.name,
    note: answer.note || "",
    review: direction === "photo" ? `Zdjęcie → ${answer.name}` : `${answer.name} → zdjęcie`,
    natureId: answer.id,
    hint: answer.kind === "animal" ? `Gdzie żyje: ${answer.where}` : `Gdzie rośnie: ${answer.where}`,
  };
  if (direction === "photo") {
    return {
      ...base,
      prompt: promptFor(answer, "photo"),
      figure: {
        type: "image",
        src: answer.photo,
        alt: "Zdjęcie do rozpoznania",
        photo: true,
      },
      options: picked.map((item) => ({ id: item.id, label: item.name })),
    };
  }
  return {
    ...base,
    prompt: promptFor(answer, "name"),
    figure: { type: "title", text: answer.name },
    choiceStyle: "photo",
    options: picked.map((item) => ({
      id: item.id,
      label: item.name,
      image: item.photo,
    })),
  };
}

export function natureItem(id) {
  return natureById(id);
}

function step(tier, index, group, detail, where, extra = {}) {
  return {
    id: `${tier}-${index}`,
    title: `${tier}.${index}`,
    group,
    tier,
    band: extra.band ?? tier,
    questions: extra.questions ?? 5,
    options: extra.options ?? (tier === 1 ? 3 : 4),
    seconds: extra.seconds ?? 0,
    detail,
    where,
    preferLike: Boolean(extra.preferLike),
  };
}

function sliceBand(moduleId, bandNo, part, parts) {
  const ids = natureItems
    .filter((item) => (moduleId === "mix" || item.module === moduleId) && item.band === bandNo)
    .slice()
    .sort((a, b) => `${a.like}:${a.name}`.localeCompare(`${b.like}:${b.name}`, "pl"))
    .map((item) => item.id);
  const size = Math.max(1, Math.ceil(ids.length / parts));
  const slice = ids.slice((part - 1) * size, part * size);
  const group = new Set(slice.length >= 5 ? slice : ids);
  return (item) => group.has(item.id);
}

const GROUP = ["", "Łatwy", "Średni", "Trudny", "Mistrz"];

export function natureLevels(moduleId) {
  const band = (n) => (item) => item.band === n;
  const upTo = (n) => (item) => item.band <= n;
  const label = {
    zwierzeta: "zwierzęta",
    drzewa: "drzewa",
    kwiaty: "kwiaty",
    warzywa: "warzywa",
    owoce: "owoce",
  }[moduleId];
  return [
    step(1, 1, "Łatwy", `Wyraźne rasy i gatunki · 5 pytań`, sliceBand(moduleId, 1, 1, 2)),
    step(1, 2, "Łatwy", `Kolejne wyraźne ${label} · 5 pytań`, sliceBand(moduleId, 1, 2, 2)),
    step(1, 3, "Łatwy", `Powtórka łatwego pasa · 5 pytań`, band(1)),
    step(1, 4, "Łatwy", `Łatwe, zdjęcie albo nazwa · 5 pytań`, band(1)),
    step(2, 1, "Średni", `Nowe odmiany i gatunki · 5 pytań`, sliceBand(moduleId, 2, 1, 2), { options: 4 }),
    step(2, 2, "Średni", `Kolejne średnie · 5 pytań`, sliceBand(moduleId, 2, 2, 2), { options: 4 }),
    step(2, 3, "Średni", `Powtórka do średniego · 5 pytań`, upTo(2), { options: 4 }),
    step(2, 4, "Średni", `Średnie, zdjęcie albo nazwa · 5 pytań`, upTo(2), { options: 4 }),
    step(3, 1, "Trudny", `Trudniejsze ${label} · 5 pytań`, sliceBand(moduleId, 3, 1, 2), { options: 4 }),
    step(3, 2, "Trudny", `Kolejne trudne · 5 pytań`, sliceBand(moduleId, 3, 2, 2), { options: 4 }),
    step(3, 3, "Trudny", `Powtórka do trudnego · 5 pytań`, upTo(3), { options: 4 }),
    step(3, 4, "Trudny", `Szeroki zestaw · 5 pytań`, upTo(3), { options: 4, preferLike: true }),
    step(4, 1, "Mistrz", `Rzadsze ${label} · 5 pytań`, band(4), { options: 4 }),
    step(4, 2, "Mistrz", `Podobne odpowiedzi · 5 pytań`, upTo(4), { options: 4, preferLike: true }),
    step(4, 3, "Mistrz", `Cała pula · 5 pytań`, upTo(4), { options: 4 }),
    step(4, 4, "Mistrz", `Na czas · 5 pytań · 20 s`, upTo(4), { options: 4, seconds: 20, preferLike: true }),
  ];
}

export function natureExamLevels() {
  const upTo = (n) => (item) => item.band <= n;
  const only = (n) => (item) => item.band === n;
  const exam = (tier, index, detail, where, extra = {}) => step(tier, index, GROUP[tier], detail, where, {
    questions: 6,
    options: tier === 1 ? 3 : 4,
    ...extra,
  });
  return [
    exam(1, 1, "Egzamin: wyraźne rasy i gatunki", only(1)),
    exam(1, 2, "Egzamin: mieszanka łatwych", upTo(1)),
    exam(1, 3, "Egzamin: powtórka łatwych", upTo(1)),
    exam(2, 1, "Egzamin: nowe gatunki", only(2), { options: 4 }),
    exam(2, 2, "Egzamin: do średniego", upTo(2), { options: 4 }),
    exam(2, 3, "Egzamin: powtórka średniego", upTo(2), { options: 4 }),
    exam(3, 1, "Egzamin: trudniejsze gatunki", only(3), { options: 4 }),
    exam(3, 2, "Egzamin: szeroka przyroda", upTo(3), { options: 4 }),
    exam(3, 3, "Egzamin: powtórka trudnego", upTo(3), { options: 4, preferLike: true }),
    exam(4, 1, "Egzamin: rzadsze gatunki", only(4), { options: 4 }),
    exam(4, 2, "Egzamin: podobne odpowiedzi", upTo(4), { options: 4, preferLike: true }),
    exam(4, 3, "Egzamin mistrza · 20 s", upTo(4), { options: 4, seconds: 20, preferLike: true }),
  ];
}

export function natureModules() {
  return MODULES;
}
