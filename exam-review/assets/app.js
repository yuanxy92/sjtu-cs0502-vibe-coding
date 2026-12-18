/* 期末复习站：导出 PDF / 打印辅助
   - 点击 [data-print] 按钮：先把懒加载图片改为立即加载并等图片就绪，再打开打印窗口
     （打印窗口中可选「另存为 PDF」或直接打印）
   - 合订本地址带 ?print=1 时，等全部配图与字体就绪后自动弹出打印窗口 */
(function () {
  function prepareImages(done, maxWait) {
    var imgs = document.querySelectorAll('img');
    var left = 0;
    var finished = false;
    function finish() {
      if (finished) {
        return;
      }
      finished = true;
      done();
    }
    function one() {
      left--;
      if (left <= 0) {
        finish();
      }
    }
    for (var i = 0; i < imgs.length; i++) {
      var img = imgs[i];
      if (img.loading === 'lazy') {
        img.loading = 'eager';
      }
      if (!img.complete) {
        left++;
        img.addEventListener('load', one);
        img.addEventListener('error', one);
      }
    }
    if (left === 0) {
      finish();
    } else {
      /* 网络慢或个别图片失败时不无限等待 */
      setTimeout(finish, maxWait || 5000);
    }
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest ? e.target.closest('[data-print]') : null;
    if (!btn || btn.disabled) {
      return;
    }
    var label = btn.textContent;
    btn.disabled = true;
    btn.textContent = '准备中…';
    prepareImages(function () {
      btn.disabled = false;
      btn.textContent = label;
      window.print();
    });
  });

  window.addEventListener('beforeprint', function () {
    var imgs = document.querySelectorAll('img[loading="lazy"]');
    for (var i = 0; i < imgs.length; i++) {
      imgs[i].loading = 'eager';
    }
  });

  /* 合订本：?print=1 自动打开打印窗口 */
  var isAutoPrint = document.body.hasAttribute('data-autoprint')
    && new URLSearchParams(location.search).get('print') === '1';
  if (isAutoPrint) {
    var note = document.createElement('div');
    note.className = 'load-note no-print';
    note.textContent = '正在加载全部配图，加载完成后会自动弹出打印窗口…';
    document.body.appendChild(note);

    window.addEventListener('load', function () {
      prepareImages(function () {
        var go = function () {
          setTimeout(function () {
            window.print();
            if (note.parentNode) {
              note.parentNode.removeChild(note);
            }
          }, 300);
        };
        if (document.fonts && document.fonts.ready) {
          document.fonts.ready.then(go);
        } else {
          go();
        }
      }, 20000);
    });
  }
})();