(define-module (mnist)
  #:use-module (guix packages)
  #:use-module (guix download)
  #:use-module (guix gexp)
  #:use-module (guix build-system trivial)
  #:use-module ((guix licenses) #:prefix license:)
  #:use-module (gnu packages compression))

(define (fichier nom empreinte)
  (origin
    (method url-fetch)
    (uri (string-append
          "https://ossci-datasets.s3.amazonaws.com/mnist/" nom ".gz"))
    (sha256 (base32 empreinte))))

(define fichiers
  (list
   (fichier "train-images-idx3-ubyte"
            "029na81z5a1c9l1a8472dgshami6f2iixs3m2ji6ym6cffzwl3s4")
   (fichier "train-labels-idx1-ubyte"
            "0p152200wwx0w65sqb65grb3v8ncjp230aykmvbbx2sm19556lim")
   (fichier "t10k-images-idx3-ubyte"
            "1rn4vfigaxn2ms24bf4jwzzflgp3hvz0gksvb8j7j70w19xjqhld")
   (fichier "t10k-labels-idx1-ubyte"
            "1imf0i194ndjxzxdx87zlgn728xx3p1qhq1ssbmnvv005vwn1bpp")))

(define-public mnist-data
  (package
    (name "mnist-data")
    (version "1998")
    (source #f)
    (build-system trivial-build-system)
    (arguments
     (list
      #:builder
      (with-imported-modules '((guix build utils))
        #~(begin
            (use-modules (guix build utils))
            (let ((dossier (string-append #$output "/share/mnist/MNIST/raw")))
              (mkdir-p dossier)
              (for-each
               (lambda (archive)
                 (let ((copie (string-append
                               dossier "/"
                               (strip-store-file-name archive))))
                   (copy-file archive copie)
                   (invoke #$(file-append gzip "/bin/gzip") "-d" copie)))
               '(#$@fichiers)))))))
    (home-page "http://yann.lecun.com/exdb/mnist/")
    (synopsis "Images de chiffres manuscrits MNIST")
    (description "Jeu de données MNIST : 70 000 images de chiffres manuscrits.")
    (license license:cc-by-sa3.0)))
