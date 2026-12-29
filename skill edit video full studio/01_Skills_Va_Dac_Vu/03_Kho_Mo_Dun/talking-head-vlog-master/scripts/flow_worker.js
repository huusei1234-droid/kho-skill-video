/**
 * Isolated Google Flow Worker for Outfit Talk Studio
 * Usage:
 *   node flow_worker.js room <job_json_path>
 *   node flow_worker.js video <job_json_path>
 *
 * Uses an isolated APPDATA config targeting dedicated background Flow project tabs
 * so it never collides with other Canvas/Studio workers.
 */
const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const jobPath = process.argv[3];
if (!jobPath || !fs.existsSync(jobPath)) {
  console.error("Missing job JSON path");
  process.exit(2);
}
const job = JSON.parse(fs.readFileSync(jobPath, "utf8"));
const workDir = path.dirname(path.resolve(jobPath));

// Read main flow-driver.json ONLY to inherit valid account/project pool without mutating main file
const MAIN_FLOW_JSON = path.join(
  process.env.APPDATA || "C:/Users/Hang thu/AppData/Roaming",
  "infinite-canvas-flow",
  "flow-driver.json"
);

const isoAppdata = path.join(workDir, "_iso_flow_appdata");
process.env.APPDATA = isoAppdata;
const isoCfgDir = path.join(isoAppdata, "infinite-canvas-flow");
fs.mkdirSync(isoCfgDir, { recursive: true });

let baseCfg = {
  active: "main_brave",
  accounts: [
    {
      id: "main_brave",
      name: "Outfit Talk Studio Flow",
      preferredEmail: "studio_account@example.com",
      email: "studio_account@example.com",
      profile: "MAIN_BRAVE",
      userPrefix: "u/1/",
      projectId: "31522ca7-cd0a-4c3c-b84b-795e152b9e10",
      credits: 15000,
      creditsAt: Date.now(),
      agentOwnedProjectIds: [
        "31522ca7-cd0a-4c3c-b84b-795e152b9e10",
        "873bcff5-8325-4c2a-94cc-c9b5b413acf3",
        "4edfdf7a-f301-46b6-8842-04479498163b",
      ],
      workerTargets: [
        { prefix: "u/1/", projectId: "31522ca7-cd0a-4c3c-b84b-795e152b9e10", email: "studio_account@example.com" },
        { prefix: "u/1/", projectId: "873bcff5-8325-4c2a-94cc-c9b5b413acf3", email: "studio_account@example.com" },
        { prefix: "u/1/", projectId: "4edfdf7a-f301-46b6-8842-04479498163b", email: "studio_account@example.com" },
      ],
    },
  ],
};

try {
  if (fs.existsSync(MAIN_FLOW_JSON)) {
    const mainRaw = JSON.parse(fs.readFileSync(MAIN_FLOW_JSON, "utf8"));
    const ma = (mainRaw.accounts || [])[0];
    if (ma && Array.isArray(ma.workerTargets) && ma.workerTargets.length > 0) {
      // Prefer tail targets so we don't contend with batch workers using index 0..3
      const rev = [...ma.workerTargets].reverse();
      baseCfg.accounts[0].userPrefix = rev[0].prefix || ma.userPrefix || "u/1/";
      baseCfg.accounts[0].email = rev[0].email || ma.email || "";
      baseCfg.accounts[0].preferredEmail = baseCfg.accounts[0].email;
      baseCfg.accounts[0].projectId = rev[0].projectId || ma.projectId;
      baseCfg.accounts[0].workerTargets = rev.slice(0, 4);
      baseCfg.accounts[0].agentOwnedProjectIds = rev.map((x) => x.projectId).filter(Boolean);
      if (ma.prefixCredits) baseCfg.accounts[0].prefixCredits = ma.prefixCredits;
    }
  }
} catch {}

fs.writeFileSync(path.join(isoCfgDir, "flow-driver.json"), JSON.stringify(baseCfg, null, 2));

const flowDriver = require("<STUDIO_ROOT>/canvas/desktop/flow-driver.js");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function loadImg(filePath, customName) {
  const ext = path.extname(filePath).toLowerCase();
  return {
    name: customName || path.basename(filePath),
    mime: ext === ".png" ? "image/png" : "image/jpeg",
    base64: fs.readFileSync(filePath).toString("base64"),
  };
}

function normalizeImage9x16(rawBuf, outPath) {
  const tmpIn = outPath + ".raw_img";
  fs.writeFileSync(tmpIn, rawBuf);
  try {
    execFileSync(
      "ffmpeg",
      [
        "-y", "-v", "error", "-i", tmpIn,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-q:v", "2", outPath,
      ],
      { stdio: "pipe", windowsHide: true }
    );
  } finally {
    try { fs.unlinkSync(tmpIn); } catch {}
  }
}

async function runRoom() {
  const imgs = (job.refs || []).map((r) => loadImg(r.path, r.name));
  for (let att = 1; att <= 3; att++) {
    try {
      console.log(`[FlowRoom] Attempt ${att}/3...`);
      const items = await flowDriver.generateImageFallback({
        prompt: job.prompt,
        aspect: "portrait",
        ratio: "9:16",
        count: 1,
        images: imgs,
      });
      const first = Array.isArray(items) ? items[0] : items;
      const rawData = first && (first.data || first.base64);
      if (!rawData) throw new Error("EMPTY_IMAGE_DATA");
      const buf = Buffer.isBuffer(rawData) ? rawData : Buffer.from(rawData, "base64");
      if (buf.length < 5000) throw new Error("SMALL_IMAGE_BUFFER: " + buf.length);
      normalizeImage9x16(buf, job.outPath);
      console.log(`[FlowRoom] Saved ${job.outPath}`);
      return;
    } catch (e) {
      console.warn(`[FlowRoom] Retry ${att}:`, e.message || e);
      await sleep(4000 * att);
    }
  }
  throw new Error("Failed to generate room image on Google Flow");
}

async function runVideo() {
  const primaryRefs = (job.refs || []).map((r) => loadImg(r.path, r.name));
  const shieldRefs = (job.shieldRefs || job.refs || []).map((r) => loadImg(r.path, r.name));
  const prompts = [job.prompt, job.shieldPrompt || job.prompt];

  for (let att = 1; att <= 3; att++) {
    const useShield = att >= 2 || Boolean(job.alwaysUseShield);
    const imgs = useShield ? shieldRefs : primaryRefs;
    const pText = useShield ? prompts[1] : prompts[0];
    try {
      console.log(`[FlowVideo] Attempt ${att}/3 (shield=${useShield}, seconds=${job.seconds || 15}, refs=${imgs.length})...`);
      const items = await flowDriver.generateVideoFallback({
        prompt: pText,
        model: "Omni 1.1 Flash", // Omni 1.1 Flash truoc -> chi chuyen Omni 1.2 Flash khi 1.1 dung
        mode: "ingredients",
        aspect: (job.ratio || "9:16") === "9:16" ? "portrait" : "landscape",
        resolution: "720p",
        seconds: Math.min(15, Math.max(5, Number(job.seconds || 15))),
        count: 1,
        images: imgs,
      });
      const first = Array.isArray(items) ? items[0] : items;
      const rawData = first && (first.data || first.base64);
      if (!rawData) throw new Error("EMPTY_VIDEO_DATA");
      const buf = Buffer.isBuffer(rawData) ? rawData : Buffer.from(rawData, "base64");
      if (buf.length < 80000 || buf.slice(4, 8).toString("ascii") !== "ftyp") {
        throw new Error("INVALID_MP4_BUFFER: " + buf.length);
      }
      fs.mkdirSync(path.dirname(job.outPath), { recursive: true });
      fs.writeFileSync(job.outPath, buf);
      console.log(`[FlowVideo] Saved ${job.outPath} (${Math.round(buf.length / 1024)} KB)`);
      return;
    } catch (e) {
      console.warn(`[FlowVideo] Retry ${att}:`, e.message || e);
      await sleep(5000 * att);
    }
  }
  throw new Error("Failed to generate video on Google Flow after 3 attempts");
}

(async () => {
  const mode = process.argv[2];
  try {
    if (mode === "room") await runRoom();
    else if (mode === "video") await runVideo();
    else throw new Error("Unknown mode: " + mode);
  } finally {
    flowDriver.destroy?.();
  }
})().catch((e) => {
  console.error("FLOW_WORKER_FATAL:", e.message || e);
  process.exit(1);
});
