"""Tracked link for a social post: link every post to the author's own book page with ?src=<platform>-<post>, not
straight to the store, so the site's analytics see the visit and the store click it leads to.
python postlink.py <book-page-url> <platform> <post-name>
  e.g. python postlink.py https://example.com/books/pocket-sudoku yt sudoku-release
platform codes: yt, tt (TikTok), x, pin, fb, ig, li"""
import sys, re
def link(url, platform, post):
    src = re.sub(r'[^a-z0-9-]+', '-', f'{platform}-{post}'.lower()).strip('-')
    return f"{url}{'&' if '?' in url else '?'}src={src}"
if __name__ == '__main__':
    print(link(*sys.argv[1:4]))
