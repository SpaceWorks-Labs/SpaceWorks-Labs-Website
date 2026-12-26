// www.spaceworkslabs.tech has no site of its own: every request moves permanently to the same path on the apex, so
// type-ins and stray backlinks land on the one indexed copy.
export default {
  fetch(request) {
    const url = new URL(request.url);
    url.hostname = 'spaceworkslabs.tech';
    url.protocol = 'https:';
    return Response.redirect(url.href, 301);
  },
};
