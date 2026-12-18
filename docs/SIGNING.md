# Signing App Weft for distribution

The 0.4.4 downloads have GitHub build attestations and no trusted publisher signatures. The Mac executable has an ad hoc signature, which does not identify a publisher. The Windows executable lacks an embedded Authenticode signature. Both MCP bundles are unsigned.

## GitHub-only distribution

Start with a [verified download](../README.md#portable-builds) or the [terminal install](../README.md#terminal-install). Both work without an app store. The terminal install pins the App Weft wheel and resolves third-party Python dependencies at install time.

For new pushes to main, [the workflow](../.github/workflows/checks.yml) builds and checks the packages on three operating systems. When all checks pass, a separate job with no source checkout collects the six named downloads, checks their hashes, and creates a single SHA256SUMS file. It uses [GitHub artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations) to bind the seven files to the source commit and workflow. The job verifies every attestation before uploading the **AppWeft-verified** artifact. No long-lived signing key is required. Public build attestations use Sigstore’s public transparency log.

For a future GitHub release, choose a successful run for the exact reviewed commit. Download its verified artifact and attach the inner files unchanged. Verify each with the [GitHub CLI](https://cli.github.com/manual/gh_attestation_verify) and the intended source digest. Check the published assets again. Do not copy attestations between builds. The repository uses [immutable GitHub releases](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity). Confirm the release tag and every asset before publishing because corrections require a new version. These checks identify the build origin. A checksum alone detects a change against a known value. Neither replaces the operating system’s publisher verification.

## Optional publisher signing

App Weft currently builds a PyInstaller directory containing the executable and its runtime. The native ZIP and Claude Desktop extension both ship that executable. Sign the native code in a clean staging directory **before** creating either archive. Keep the original directory layout for the CLI, MCP server and background workers. The current build scripts do not automate trusted signing.

Choose a fixed reviewed Git commit. Build on each target OS, then transfer only the verified build artifacts into a protected signing environment. Restrict key access to approved release operators. Never commit or upload private keys, tokens or passwords to an issue, chat, build log or release. Never make signing credentials available to pull requests.

## macOS direct downloads

1. Check [Apple’s fee waiver rules](https://developer.apple.com/help/account/membership/fee-waivers/) if an eligible organization maintains the project. Enroll in the [Apple Developer Program](https://developer.apple.com/help/account/membership/program-enrollment/). For Indian enrollment, use the Apple Developer app. Choose the intended publisher before requesting certificates.
2. In Xcode, open **Settings → Accounts → Manage Certificates** for that team and create a **Developer ID Application** identity. Check that `security find-identity -v -p codesigning` lists it with its private key available. Only a separate .pkg installer needs the additional Developer ID Installer certificate.
3. Follow [Apple’s code signing guidance](https://developer.apple.com/documentation/xcode/creating-distribution-signed-code-for-the-mac/). Inspect nested executables, Python extensions, libraries and frameworks. Sign inside out, with hardened runtime and secure timestamps. Avoid blanket entitlements. Verify that the packaged application still loads Python and launches MCP workers. The current executable is a command-line program, so do not assume the build produced an .app.
4. For offline verification of the standalone download, package the signed directory in a signed disk image. Set up a local Keychain profile with `xcrun notarytool store-credentials AppWeft`. Submit the finished disk image using the [Apple notarization workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow/). Run the following only in the release environment, substituting the actual filename.

```sh
xcrun notarytool submit AppWeft.dmg --keychain-profile AppWeft --wait
# Continue only after the service returns Accepted.
xcrun stapler staple AppWeft.dmg
xcrun stapler validate AppWeft.dmg
spctl --assess --type open --context context:primary-signature -vv AppWeft.dmg
```

5. Check the extracted executable with `codesign --verify --strict --verbose=2 appweft/appweft` and inspect its signer with `codesign -dv --verbose=4 appweft/appweft`. Check all nested code too. Verify a real quarantined download on a fresh Mac. Apple cannot staple a ticket directly to a ZIP. Test the extension separately since it does not contain the disk image.

## Windows direct downloads

1. Obtain a trusted Authenticode code-signing certificate or hosted service for the intended publisher. Confirm eligibility, hardware or cloud key custody and support for signing these files before buying. Check [Microsoft’s current Public Trust regions](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart). [SignPath Foundation](https://signpath.org/terms) is a possible open-source route subject to acceptance and prior release requirements. The foundation is the publisher under that program.
2. Use the issuer's approved client or the [Windows SDK SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool) with the selected identity. Use SHA-256 and the issuer's RFC 3161 timestamp service. Inventory bundled binaries and preserve third-party signatures. Sign the App Weft executable before building the ZIP and extension. Sign any separate installer after packaging.
3. Run `signtool verify /pa /v appweft\\appweft.exe` on the extracted executable from each download. Confirm the publisher, timestamp and trust chain. Test on a clean machine with normal protections enabled. [SmartScreen reputation](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) can still affect new signed downloads.

## Claude Desktop extensions

The MCPB signature is separate from platform signing. Package the signed runtime, check the extension manifest and compare the executable bytes with the standalone build. Use [MCPB signing and verification](https://github.com/modelcontextprotocol/mcpb/blob/main/CLI.md) with a compatible signing identity. Confirm issuer and client policy compatibility, especially if a provider holds a non-exportable private key. Do not extract a protected key or assume a self-signed certificate establishes publisher trust.

Verify both final bundles with `mcpb verify FILE.mcpb`. Validate trust in the target Claude Desktop versions and use a fresh project for a real tool call.

## Verify the final bytes

- Recompute SHA256SUMS after all signing, stapling and packaging. Any later rebuild invalidates the prior artifact comparison.
- On each platform, test a fresh download with default OS protections, installation, dashboard, MCP discovery, workers, saved outputs, two-way handoff, restart and cleanup. Exercise desktop-only and terminal-only setups separately.
- Record the commit, final hashes, platform signatures, notarization reference and results in the release review. Keep the release in draft until review and publication approval.
