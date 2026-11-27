/* ShuziLens Studio — Runtime Props, Theme & Interactive Timeline Controller */
(function () {
  function readProps(defaults) {
    let parsed = {};
    try {
      const params = new URLSearchParams(window.location.search);
      const raw = params.get("props");
      if (raw) parsed = JSON.parse(raw);
      const theme = params.get("theme");
      if (theme) document.documentElement.setAttribute("data-theme", theme);
    } catch (_) {}
    if (window.__SL_PROPS__ && typeof window.__SL_PROPS__ === "object") {
      parsed = Object.assign({}, parsed, window.__SL_PROPS__);
    }
    if (parsed.theme) {
      document.documentElement.setAttribute("data-theme", parsed.theme);
    }
    return Object.assign({}, defaults, parsed);
  }

  function ensureTimeline(id, durationSec, buildFn) {
    window.__timelines = window.__timelines || {};
    if (typeof gsap === "undefined") return null;

    const tl = gsap.timeline({ paused: true });
    buildFn(tl);
    window.__timelines[id] = tl;

    if (!window.__HYPERFRAMES_CAPTURE__) {
      try {
        const params = new URLSearchParams(window.location.search);
        const tParam = params.get("t");
        if (tParam !== null && !Number.isNaN(parseFloat(tParam))) {
          tl.pause(Math.max(0, Math.min(durationSec, parseFloat(tParam))), false);
        } else {
          tl.repeat(-1).repeatDelay(1.1).play(0);
        }
      } catch (_) {
        tl.repeat(-1).repeatDelay(1.1).play(0);
      }

      window.addEventListener("message", (ev) => {
        const msg = ev.data || {};
        if (msg.type === "sl:seek" && typeof msg.time === "number") {
          tl.pause(Math.max(0, Math.min(durationSec, msg.time)), false);
        } else if (msg.type === "sl:play") {
          tl.repeat(-1).repeatDelay(1.1).play();
        } else if (msg.type === "sl:pause") {
          tl.pause();
        } else if (msg.type === "sl:restart") {
          tl.repeat(-1).repeatDelay(1.1).play(0);
        } else if (msg.type === "sl:theme" && msg.theme) {
          document.documentElement.setAttribute("data-theme", msg.theme);
        }
      });
    }
    return tl;
  }

  window.SLKit = { readProps, ensureTimeline };
})();
