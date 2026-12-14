// A {youtube-short} card: pressing play puts YouTube's player in the picture's place. Until then the
// page loads nothing from YouTube. A click with a modifier key, or with no JavaScript, opens YouTube.
document.addEventListener("click", (event) => {
  const thumb = event.target instanceof Element ? event.target.closest(".yt-short-thumb") : null;
  if (!thumb || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  const card = thumb.closest(".yt-short");
  const player = document.createElement("div");
  player.className = "yt-short-player";
  const frame = document.createElement("iframe");
  frame.src = `https://www.youtube-nocookie.com/embed/${card.dataset.ytShort}?autoplay=1&playsinline=1&rel=0`;
  frame.title = card.dataset.title;
  frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
  frame.allowFullscreen = true;
  player.append(frame);
  thumb.replaceWith(player);
  frame.focus();
});
