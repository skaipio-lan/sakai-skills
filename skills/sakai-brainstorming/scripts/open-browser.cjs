const { spawn } = require('child_process');

function browserLauncherForPlatform(url, {
  platform = process.platform,
  osRelease = require('os').release(),
  env = process.env
} = {}) {
  const isWSL = platform === 'linux' && /microsoft/i.test(osRelease);
  if (platform === 'darwin') return { bin: 'open', args: [url] };
  if (platform === 'win32' || isWSL) {
    return { bin: 'rundll32.exe', args: ['url.dll,FileProtocolHandler', url] };
  }
  if (env.DISPLAY || env.WAYLAND_DISPLAY) return { bin: 'xdg-open', args: [url] };
  return null;
}

// Some desktop openers become the browser itself. Exit as soon as the
// desktop takes over so stopping the managed task tree leaves it alone.
if (require.main === module && process.send) {
  process.once('message', ({ port, key }) => {
    const launcher = browserLauncherForPlatform(`http://127.0.0.1:${port}/?key=${key}`);
    if (!launcher) process.exit(2);

    const browser = spawn(launcher.bin, launcher.args, {
      detached: true, stdio: 'ignore', windowsHide: true
    });
    browser.once('error', () => { process.exitCode = 1; });
    browser.unref();
    process.disconnect();
  });
}

module.exports = { browserLauncherForPlatform };
