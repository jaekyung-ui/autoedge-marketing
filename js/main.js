    // Scroll reveal
    const reveals = document.querySelectorAll('.reveal');
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });
    reveals.forEach(el => observer.observe(el));

    // Bottom-nav active state
    (function() {
      var path = window.location.pathname.replace(/\.html$/, '');
      if (path.length > 1 && path.endsWith('/')) path = path.slice(0, -1);
      document.querySelectorAll('.bottom-nav .bn-item[data-path]').forEach(function(el) {
        var p = el.getAttribute('data-path');
        var match = false;
        if (p === '/') match = path === '' || path === '/';
        else if (p === '/blog') match = path === '/blog' || path.indexOf('/blog/') === 0;
        else if (p === '/reviews') match = path === '/reviews' || path.indexOf('/reviews/') === 0;
        else match = path === p;
        if (match) el.classList.add('active');
      });
    })();
