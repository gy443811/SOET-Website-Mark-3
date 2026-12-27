document.documentElement.classList.add('js-enabled');

document.addEventListener('DOMContentLoaded', function () {

  /* ---------- Mobile navigation toggle + outside/Escape close ---------- */
  var toggle = document.getElementById('navToggle');
  var navList = document.getElementById('navList');
  if (toggle && navList) {
    function closeMobileNav() {
      navList.classList.remove('open');
      toggle.classList.remove('is-open');
      toggle.setAttribute('aria-expanded', 'false');
    }

    toggle.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = navList.classList.toggle('open');
      toggle.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
    });

    document.querySelectorAll('.has-dropdown > a').forEach(function (link) {
      link.addEventListener('click', function (e) {
        if (window.innerWidth <= 720) {
          e.preventDefault();
          var parent = link.parentElement;
          document.querySelectorAll('.has-dropdown.open').forEach(function (other) {
            if (other !== parent) other.classList.remove('open');
          });
          parent.classList.toggle('open');
        }
      });
    });

    document.addEventListener('click', function (e) {
      if (window.innerWidth <= 720 && navList.classList.contains('open')) {
        if (!navList.contains(e.target) && !toggle.contains(e.target)) {
          closeMobileNav();
        }
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeMobileNav();
    });
  }

  /* ---------- Carousel (Labs & Infrastructure) — FIXED thumbs inside root ---------- */
  document.querySelectorAll('[data-carousel]').forEach(function (root) {
    var slides = root.querySelectorAll('.carousel-slide');
    var thumbs = root.querySelectorAll('.carousel-thumbs button');
    var index = 0;

    function show(i) {
      if (!slides.length) return;
      index = (i + slides.length) % slides.length;
      slides.forEach(function (s, n) { s.classList.toggle('active', n === index); });
      thumbs.forEach(function (t, n) {
        t.classList.toggle('active', n === index);
        t.setAttribute('aria-pressed', String(n === index));
      });
    }

    var prev = root.querySelector('.carousel-arrow.prev');
    var next = root.querySelector('.carousel-arrow.next');
    if (prev) prev.addEventListener('click', function () { show(index - 1); });
    if (next) next.addEventListener('click', function () { show(index + 1); });
    thumbs.forEach(function (t, n) { t.addEventListener('click', function () { show(n); }); });

    show(0);
  });

  /* ---------- Faculty directory: search + designation + specialization ---------- */
  var facultySearch = document.getElementById('facultySearch');
  var facultyDesig = document.getElementById('facultyDesig');
  var facultySpec = document.getElementById('facultySpec');
  var facultyReset = document.getElementById('facultyReset');
  var facultyCount = document.getElementById('facultyCount');
  var facultyEmpty = document.getElementById('facultyEmpty');
  var facultyCards = document.querySelectorAll('[data-faculty-card]');

  function filterFaculty() {
    var term = facultySearch ? facultySearch.value.trim().toLowerCase() : '';
    var desig = facultyDesig ? facultyDesig.value : '';
    var spec = facultySpec ? facultySpec.value : '';
    var visible = 0;

    facultyCards.forEach(function (card) {
      var haystack = [
        card.dataset.name || '',
        card.dataset.designation || '',
        card.dataset.spec || '',
        card.dataset.qual || ''
      ].join(' ').toLowerCase();

      var okText = !term || haystack.indexOf(term) !== -1;
      var okDesig = !desig || (card.dataset.designation || '') === desig;
      var okSpec = !spec || (card.dataset.spec || '') === spec;
      var show = okText && okDesig && okSpec;
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });

    if (facultyCount) {
      facultyCount.textContent = 'Showing ' + visible + ' of ' + facultyCards.length + ' faculty';
    }
    if (facultyEmpty) {
      facultyEmpty.style.display = (facultyCards.length && visible === 0) ? '' : 'none';
    }
    if (facultyReset) {
      facultyReset.style.display = (term || desig || spec) ? '' : 'none';
    }
  }
  if (facultySearch) facultySearch.addEventListener('input', filterFaculty);
  if (facultyDesig) facultyDesig.addEventListener('change', filterFaculty);
  if (facultySpec) facultySpec.addEventListener('change', filterFaculty);
  if (facultyReset) {
    facultyReset.addEventListener('click', function () {
      if (facultySearch) facultySearch.value = '';
      if (facultyDesig) facultyDesig.value = '';
      if (facultySpec) facultySpec.value = '';
      filterFaculty();
    });
  }

  /* ---------- Academics: programme search + degree pills ---------- */
  var courseSearch = document.getElementById('courseSearch');
  var courseCards = document.querySelectorAll('[data-course-card]');
  var courseEmpty = document.getElementById('courseEmpty');
  var degreeBtns = document.querySelectorAll('[data-degree-filter]');
  var activeDegree = '';

  function filterCourses() {
    var term = courseSearch ? courseSearch.value.trim().toLowerCase() : '';
    var visible = 0;
    courseCards.forEach(function (card) {
      var hay = (card.dataset.search || '').toLowerCase();
      var deg = card.dataset.degree || '';
      var show = (!term || hay.indexOf(term) !== -1) && (!activeDegree || deg === activeDegree);
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });
    if (courseEmpty) {
      courseEmpty.style.display = (courseCards.length && visible === 0) ? '' : 'none';
    }
  }
  if (courseSearch) courseSearch.addEventListener('input', filterCourses);
  degreeBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeDegree = btn.dataset.degreeFilter || '';
      degreeBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      filterCourses();
    });
  });

  /* ---------- Academics course detail: semester filter pills ---------- */
  var semBtns = document.querySelectorAll('[data-sem-filter]');
  var semBlocks = document.querySelectorAll('[data-sem-block]');
  semBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var val = btn.dataset.semFilter || '';
      semBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      semBlocks.forEach(function (blk) {
        blk.style.display = (!val || blk.dataset.semBlock === val) ? '' : 'none';
      });
    });
  });

  /* ---------- News: notice category pills ---------- */
  var noticeBtns = document.querySelectorAll('[data-notice-filter]');
  var noticeCards = document.querySelectorAll('[data-notice-card]');
  noticeBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var cat = btn.dataset.noticeFilter || '';
      noticeBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      noticeCards.forEach(function (card) {
        card.style.display = (!cat || card.dataset.category === cat) ? '' : 'none';
      });
    });
  });

  /* ---------- News: gallery category pills ---------- */
  var galleryBtns = document.querySelectorAll('[data-gallery-filter]');
  var galleryItems = document.querySelectorAll('[data-album-cat]');
  galleryBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var cat = btn.dataset.galleryFilter || '';
      galleryBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      galleryItems.forEach(function (item) {
        item.style.display = (!cat || item.dataset.albumCat === cat) ? '' : 'none';
      });
    });
  });

  /* ---------- Committees: accessible tabs + safe URL sync ---------- */
  var committeeTabs = document.querySelectorAll('[data-committee-tab]');
  var committeePanels = document.querySelectorAll('[data-committee-panel]');

  function activateCommittee(slug, pushUrl) {
    var matched = false;
    committeeTabs.forEach(function (t) {
      var isMatch = t.dataset.committeeTab === slug;
      if (isMatch) matched = true;
      t.classList.toggle('active', isMatch);
      t.setAttribute('aria-selected', String(isMatch));
    });
    committeePanels.forEach(function (p) {
      p.classList.toggle('active', p.dataset.committeePanel === slug);
    });
    if (matched && pushUrl && window.history && window.history.replaceState) {
      var url = new URL(window.location.href);
      url.searchParams.set('c', slug);
      window.history.replaceState({}, '', url.toString());
    }
  }

  committeeTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      activateCommittee(tab.dataset.committeeTab, true);
    });
  });

  var params = new URLSearchParams(window.location.search);
  var requested = params.get('c');
  if (requested && committeeTabs.length) {
    var hasMatch = Array.prototype.some.call(committeeTabs, function (t) {
      return t.dataset.committeeTab === requested;
    });
    if (hasMatch) activateCommittee(requested, false);
  }

  /* ---------- Gallery Lightbox (supports image + video + caption + keyboard) ---------- */
  var lightbox = document.getElementById('lightbox');
  if (lightbox) {
    var lbImg = document.getElementById('lightboxImg');
    var lbVideo = document.getElementById('lightboxVideo');
    var lbCaption = document.getElementById('lightboxCaption');
    var lbCounter = document.getElementById('lightboxCounter');
    var lbClose = document.getElementById('lightboxClose');
    var prevBtn = document.getElementById('lightboxPrev');
    var nextBtn = document.getElementById('lightboxNext');
    var items = [];
    var idx = 0;

    function stopVideo() {
      if (lbVideo) {
        lbVideo.pause();
        lbVideo.removeAttribute('src');
        lbVideo.style.display = 'none';
      }
    }

    function renderLightbox() {
      if (!items.length) return;
      var current = items[idx];
      if (current.type === 'video') {
        lbImg.style.display = 'none';
        lbVideo.style.display = 'block';
        lbVideo.src = current.url;
      } else {
        stopVideo();
        lbImg.style.display = 'block';
        lbImg.src = current.url;
        lbImg.alt = current.caption || 'Gallery photo';
      }
      if (lbCaption) lbCaption.textContent = current.caption || '';
      if (lbCounter) lbCounter.textContent = (idx + 1) + ' / ' + items.length;
      var multi = items.length > 1;
      if (prevBtn) prevBtn.style.display = multi ? '' : 'none';
      if (nextBtn) nextBtn.style.display = multi ? '' : 'none';
    }

    function closeLightbox() {
      stopVideo();
      lightbox.classList.remove('open');
      document.body.style.overflow = '';
    }

    document.querySelectorAll('[data-album-json]').forEach(function (trigger) {
      trigger.addEventListener('click', function () {
        var el = document.getElementById(trigger.dataset.albumJson);
        if (!el) return;
        try {
          items = JSON.parse(el.textContent) || [];
        } catch (err) {
          items = [];
        }
        idx = 0;
        if (items.length) {
          renderLightbox();
          lightbox.classList.add('open');
          document.body.style.overflow = 'hidden';
        }
      });
    });

    if (prevBtn) prevBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      idx = (idx - 1 + items.length) % items.length;
      renderLightbox();
    });
    if (nextBtn) nextBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      idx = (idx + 1) % items.length;
      renderLightbox();
    });
    if (lbClose) lbClose.addEventListener('click', closeLightbox);
    lightbox.addEventListener('click', function (e) {
      if (e.target === lightbox) closeLightbox();
    });
    document.addEventListener('keydown', function (e) {
      if (!lightbox.classList.contains('open')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft' && items.length > 1) {
        idx = (idx - 1 + items.length) % items.length;
        renderLightbox();
      }
      if (e.key === 'ArrowRight' && items.length > 1) {
        idx = (idx + 1) % items.length;
        renderLightbox();
      }
    });
  }

  /* ---------- Scroll reveal (safe threshold so tall sections never stick hidden) ---------- */
  var revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && revealEls.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in-view');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.04, rootMargin: '0px 0px -10px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in-view'); });
  }

  /* ---------- Header shadow & Back-to-top ---------- */
  var header = document.getElementById('siteHeader');
  var topBtn = document.getElementById('backToTop');
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('scrolled', y > 16);
    if (topBtn) topBtn.classList.toggle('show', y > 420);
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
  if (topBtn) {
    topBtn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
});
