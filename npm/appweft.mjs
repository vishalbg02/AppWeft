#!/usr/bin/env node
// No lifecycle scripts. Only the explicit appweft command fetches a build.
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdir, mkdtemp, writeFile, rm, rename, stat, readFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { realpathSync } from "node:fs";

const version = "0.4.4";
const builds = {
  "darwin-arm64": ["macOS-arm64", "c7fd8327b4995cb68df9361e7d6536e495599166e19b0c1638ab1889481ea18f"],
  "win32-x64": ["Windows-amd64", "2e8691dcb48234a7eb65ffe752da1daaed2a39591d7dbaa39d58ecde52eef074"],
};

export function verify(bytes, expected) {
  if (createHash("sha256").update(bytes).digest("hex") !== expected)
    throw new Error("App Weft download failed SHA-256 verification. Nothing was extracted.");
}

function run(command, args, options = {}) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { shell: false, stdio: "inherit", ...options });
    child.once("error", reject);
    child.once("exit", (code) => resolve(code ?? 1));
  });
}

async function installed(path, expected) {
  try {
    const digest = await readFile(join(path, "verified"), "ascii");
    if (digest !== expected) throw new Error("Unexpected App Weft cache marker.");
    const binary = join(path,"appweft",process.platform === "win32" ? "appweft.exe" : "appweft");
    if (!(await stat(binary)).isFile()) throw new Error("Invalid App Weft installation.");
    return binary;
  } catch (error) {
    if (error.code === "ENOENT") return null;
    throw error;
  }
}

export async function install(platform = process.platform + "-" + process.arch) {
  const pair = builds[platform];
  if (!pair) throw new Error("App Weft needs Apple Silicon or Windows x64. See https://github.com/vishalbg02/AppWeft#terminal-install");
  const [label, hash] = pair;
  const root = join(homedir(), ".appweft", "releases");
  const target = join(root, version + "-" + label);
  const cached = await installed(target, hash);
  if (cached) return cached;
  console.error("Downloading App Weft " + version + " for " + label + " from GitHub…");
  const url = "https://github.com/vishalbg02/AppWeft/releases/download/v" +
    version + "/App-Weft-" + version + "-" + label + ".zip";
  const response = await fetch(url, {signal: AbortSignal.timeout(240000)});
  if (!response.ok) throw new Error("GitHub returned HTTP " + response.status);
  const bytes = new Uint8Array(await response.arrayBuffer());
  verify(bytes, hash);
  await mkdir(root, {recursive:true, mode:0o700});
  const temp = await mkdtemp(join(root, ".download-"));
  try {
    const archive = join(temp,"release.zip");
    await writeFile(archive, bytes, {flag:"wx", mode:0o600});
    const windows = process.platform === "win32";
    const tool = windows ? join(process.env.SystemRoot, "System32", "tar.exe") : "/usr/bin/ditto";
    const args = windows ? ["-xf", archive, "-C", temp] : ["-x","-k",archive,temp];
    if (await run(tool, args, {stdio:["ignore","ignore","inherit"]}) !== 0)
      throw new Error("Could not extract the verified App Weft ZIP.");
    await rm(archive);
    await writeFile(join(temp,"verified"), hash, {flag:"wx"});
    if (!(await installed(temp, hash))) throw new Error("Missing App Weft executable.");
    try {
      await rename(temp,target);
    } catch (error) {
      // Another simultaneous install may have completed first.
      if (!(await installed(target, hash))) throw error;
    }
    return await installed(target, hash);
  } finally {
    await rm(temp,{force:true,recursive:true});
  }
}

if (process.argv[1] && pathToFileURL(realpathSync(resolve(process.argv[1]))).href === import.meta.url) {
  try {
    const binary = await install();
    process.exitCode = await run(binary, process.argv.slice(2));
  } catch (error) {
    console.error("App Weft: " + error.message);
    process.exitCode = 1;
  }
}
