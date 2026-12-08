module.exports = {ci: {
  collect: {
    startServerCommand: 'python3 -u -m http.server 8765 --bind 127.0.0.1 --directory ..',
    startServerReadyPattern: 'Serving HTTP|GET',
    startServerReadyTimeout: 10000,
    url: ['/', '/engineering.html', '/products.html', '/work.html', '/about.html', '/get-started.html', '/mercanti-one.html', '/mercanti-shop.html', '/ballyclare-medical.html'].map(p => 'http://127.0.0.1:8765'+p),
    numberOfRuns: 1,
    settings: {chromeFlags: '--no-sandbox'}
  },
  assert: {assertions: Object.fromEntries(['performance','accessibility','best-practices','seo'].map(c=>['categories:'+c,['warn',{minScore:0.9}]]))},
  upload: {target:'filesystem',outputDir:'.lighthouseci/reports'}
}};
