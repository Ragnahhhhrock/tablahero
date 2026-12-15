import sys, cv2, numpy as np, os
clip, a, b, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
ims=[]; t=a
while t<=b:
    p=f'/home/user/promo/cap/{clip}/{int(t*30):05d}.jpg'
    if os.path.exists(p):
        im=cv2.resize(cv2.imread(p),(216,384)); cv2.putText(im,f'{t:.1f}',(5,375),0,0.8,(0,255,255),2); ims.append(im)
    t+=step
rows=[np.hstack(ims[i:i+8]+[np.zeros_like(ims[0])]*(8-len(ims[i:i+8]))) for i in range(0,len(ims),8)]
cv2.imwrite(sys.argv[5], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
