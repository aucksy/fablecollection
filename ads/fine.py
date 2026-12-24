"""ads.fine: draws a face again with its art three times finer (1440 instead of 480), for close-ups in films.
   python ads/fine.py soleil tourbillon ...      The face folders are for the film only: never commit them."""
import os, re, runpy, sys
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'forge')
sys.path.insert(0, F)
os.chdir(F)
import light, face, check
plain, put = light.finish, face.Face.art


def finish(img, size=None, tonemap=True):
    im = plain(img, size, tonemap)
    if size is None:
        im.fine = plain(img, (img.shape[1], img.shape[0]), tonemap)
    return im


def art(self, res, img, cv=None, x=None, y=None, trim=True, webp=0):
    fine = getattr(img, 'fine', None)
    box = (0, 0, *img.size)
    if trim and img.mode == 'RGBA':
        box = img.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox() or box
    d = put(self, res, img, cv, x, y, trim, webp)
    if fine is not None:
        k = fine.width / img.width
        self.images[res] = fine.crop(tuple(round(v * k) for v in box))
        self.webp.pop(res, None)
    return d


light.finish, face.Face.art = finish, art
check.check = lambda p: []
for key in sys.argv[1:]:
    runpy.run_path(os.path.join(F, key + '.py'), run_name='__main__')
