import test from "node:test";
import assert from "node:assert/strict";
import { install, verify } from "./appweft.mjs";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";

test("a changed ZIP cannot pass the integrity check", () => {
  const hash = createHash("sha256").update("original").digest("hex");
  verify(Buffer.from("original"),hash);
  assert.throws(()=>verify(Buffer.from("changed"),hash),/SHA-256/);
});

test("unsupported OS and CPU combinations stop before download", async () => {
  for (const os of ["darwin-x64","win32-arm64","linux-x64"])
    await assert.rejects(install(os),/Apple Silicon/);
});

test("pinned version and public ZIP hashes match the GitHub release", async () => {
  const launcher = await readFile(new URL("./appweft.mjs",import.meta.url),"utf8");
  const {version} = JSON.parse(await readFile(new URL("./package.json",import.meta.url)));
  assert.ok(launcher.includes('const version = "'+version+'"'));
  const resp = await fetch("https://github.com/vishalbg02/AppWeft/releases/download/v"+version+"/SHA256SUMS");
  assert.ok(resp.ok);
  const sums=await resp.text();
  for(const name of ["macOS-arm64","Windows-amd64"]){
    const row = sums.split("\n").find(l=>l.trim().endsWith("App-Weft-"+version+"-"+name+".zip"));
    const digest = row?.split(/\s+/)[0];
    assert.match(digest,/^[a-f0-9]{64}$/);
    assert.ok(launcher.includes('["'+name+'", "'+digest+'"]'));
  }
});
