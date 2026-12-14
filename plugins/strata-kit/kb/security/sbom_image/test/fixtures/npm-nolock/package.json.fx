{
  "name": "fixture-npm-nolock",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "preinstall": "node -e \"require('fs').writeFileSync('SBOM_MARKER','preinstall')\"",
    "install": "node -e \"require('fs').writeFileSync('SBOM_MARKER','install')\"",
    "postinstall": "node -e \"require('fs').writeFileSync('SBOM_MARKER','postinstall')\"",
    "prepare": "node -e \"require('fs').writeFileSync('SBOM_MARKER','prepare')\""
  }
}
