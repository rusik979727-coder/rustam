// Builds Белес есеп.app for Apple Silicon (arm64) and Intel (x64) Macs.
// Usage: npm install && npm run build   → dist/*.zip
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const { packager } = require('@electron/packager');
const png2icons = require('png2icons');

(async () => {
  const root = __dirname;
  const appDir = path.join(root, 'app');
  fs.rmSync(appDir, { recursive: true, force: true });
  fs.mkdirSync(appDir);
  for (const f of ['index.html', 'icon.svg', 'manifest.webmanifest']) {
    fs.copyFileSync(path.join(root, '..', f), path.join(appDir, f));
  }
  const icns = png2icons.createICNS(fs.readFileSync(path.join(root, 'icon.png')), png2icons.BICUBIC, 0);
  fs.writeFileSync(path.join(root, 'icon.icns'), icns);

  const out = path.join(root, 'dist');
  fs.rmSync(out, { recursive: true, force: true });
  for (const arch of ['arm64', 'x64']) {
    const [dir] = await packager({
      dir: root,
      name: 'Белес есеп',
      executableName: 'Beles',
      appBundleId: 'kz.beles.esep',
      appCategoryType: 'public.app-category.business',
      platform: 'darwin',
      arch,
      icon: path.join(root, 'icon.icns'),
      out,
      overwrite: true,
      asar: true,
      ignore: [/^\/dist/, /^\/node_modules/, /^\/build\.js$/, /^\/icon\.(png|icns)$/],
    });
    const zip = path.join(out, `Beles-esep-mac-${arch === 'arm64' ? 'M' : 'Intel'}.zip`);
    // -y keeps the framework symlinks intact, which macOS needs.
    execSync(`cd "${dir}" && zip -qry "${zip}" "Белес есеп.app"`);
    console.log('built', zip, (fs.statSync(zip).size / 1e6).toFixed(1), 'MB');
  }
})();
