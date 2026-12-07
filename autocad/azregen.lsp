; AZ-REGEN CAD Toolkit - AutoCAD native preview
; SPDX-License-Identifier: Apache-2.0
; Read only: no edits, rescaling, file writes or network access.

(defun azr:get (code data) (cdr (assoc code data)))

(defun azr:units (n / a)
  (setq a (assoc n '((0 . "Unitless") (1 . "Inches") (2 . "Feet")
                    (4 . "Millimeters") (5 . "Centimeters") (6 . "Meters"))))
  (if a (cdr a) (strcat "INSUNITS=" (itoa n))))

(defun azr:inc (key counts / a)
  (if (setq a (assoc key counts))
    (subst (cons key (1+ (cdr a))) a counts)
    (cons (cons key 1) counts)))

(defun azr:count (key counts / a)
  (if (setq a (assoc key counts)) (cdr a) 0))

(defun azr:geometry (data tol / kind p q r)
  (setq kind (azr:get 0 data))
  (cond
    ((= kind "LINE")
     (setq p (azr:get 10 data) q (azr:get 11 data))
     (if (and p q (<= (distance p q) tol)) "SHORT_LINE"))
    ((member kind '("CIRCLE" "ARC"))
     (setq r (azr:get 40 data))
     (if (and (numberp r) (<= r tol)) "SMALL_RADIUS"))
    (T nil)))

(defun azr:point< (a b)
  (cond ((null a) nil)
        ((< (car a) (car b)) T)
        ((> (car a) (car b)) nil)
        (T (azr:point< (cdr a) (cdr b)))))

(defun azr:linekey (data / a b)
  (setq a (azr:get 10 data) b (azr:get 11 data))
  (if (and a b)
    (if (azr:point< b a) (list b a) (list a b))))

(defun azr:key< (a b)
  (cond ((azr:point< (car a) (car b)) T)
        ((azr:point< (car b) (car a)) nil)
        (T (azr:point< (cadr a) (cadr b)))))

(defun azr:record< (a b)
  (cond ((azr:key< (car a) (car b)) T)
        ((azr:key< (car b) (car a)) nil)
        (T (< (nth 2 a) (nth 2 b)))))

(defun azr:scan (/ ss i n ent data kind layer code units counts layers findings flags lines key prev rec)
  (setq ss (ssget "_X" '((410 . "Model")))
        flags (ssadd) i 0.0 n (if ss (sslength ss) 0)
        units (getvar "INSUNITS"))
  (while (< i n)
    (setq ent (ssname ss i) data (entget ent)
          kind (azr:get 0 data) layer (azr:get 8 data)
          counts (azr:inc kind counts)
          layers (azr:inc layer layers)
          code (azr:geometry data 0.000001))
    (if code
      (progn (setq findings (azr:inc code findings)) (ssadd ent flags)))
    (if (and layer (not (tblsearch "LAYER" layer)))
      (progn (setq findings (azr:inc "UNDEFINED_LAYER" findings)) (ssadd ent flags)))
    (if (and (= kind "INSERT") (azr:get 2 data)
             (not (tblsearch "BLOCK" (azr:get 2 data))))
      (progn (setq findings (azr:inc "MISSING_BLOCK" findings)) (ssadd ent flags)))
    (if (and (= kind "LINE") (setq key (azr:linekey data)))
      (setq lines (cons (list key ent i) lines)))
    (setq i (1+ i)))
  ; Unique scan index prevents vl-sort from collapsing equal records.
  (if lines
    (progn
      (setq lines (vl-sort lines 'azr:record<))
      (foreach rec lines
        (if (and prev (equal (car prev) (car rec) 0.0))
          (progn
            (setq findings (azr:inc "COINCIDENT_LINE" findings))
            (ssadd (cadr prev) flags)
            (ssadd (cadr rec) flags)))
        (setq prev rec))))
  (list units n layers counts findings flags))

(defun azr:summary (r / u f)
  (setq u (nth 0 r) f (nth 4 r))
  (strcat "AZ-REGEN CAD Toolkit | Native Preview"
    "\nDeclared units: " (azr:units u)
    "\nExpected: Centimeters - " (if (= u 5) "MATCH" "MISMATCH")
    "\nModel entities: " (itoa (nth 1 r))
    "\nUsed layers: " (itoa (length (nth 2 r)))
    "\nShort lines: " (itoa (azr:count "SHORT_LINE" f))
    "\nSmall circle/arc radii: " (itoa (azr:count "SMALL_RADIUS" f))
    "\nCoincident lines (extra copies): " (itoa (azr:count "COINCIDENT_LINE" f))
    "\nMissing block references: " (itoa (azr:count "MISSING_BLOCK" f))
    "\nUndefined layers: " (itoa (azr:count "UNDEFINED_LAYER" f))
    "\nFlagged entities: " (itoa (sslength (nth 5 r)))
    "\n\nRead-only. No geometry or units changed."))

(defun c:AZREGEN (/ r msg item)
  (setq r (azr:scan) msg (azr:summary r))
  (princ (strcat "\n" msg "\n--- Entity types ---"))
  (foreach item (nth 3 r)
    (princ (strcat "\n" (car item) ": " (itoa (cdr item)))))
  (princ "\n--- Layers ---")
  (foreach item (nth 2 r)
    (princ (strcat "\n" (car item) ": " (itoa (cdr item)))))
  (alert msg)
  (princ "\nRun AZREGENFIND in the Model tab to select flagged entities.")
  (princ))

(defun c:AZREGENFIND (/ r flags)
  (if (/= (getvar "TILEMODE") 1)
    (princ "\nSwitch to the Model tab first.")
    (progn
      (setq r (azr:scan) flags (nth 5 r))
      (if (> (sslength flags) 0)
        (progn
          (sssetfirst nil flags)
          (princ (strcat "\nFlagged entities selected: " (itoa (sslength flags)))))
        (progn (sssetfirst nil nil) (princ "\nNo entity-level findings.")))
      (princ "\nReview findings before edits. Unit mismatch is not selectable.")))
  (princ))

(defun c:AZREGENTEST (/ tests passed result)
  (setq tests
    (list
      (equal (azr:units 5) "Centimeters")
      (equal (azr:units 6) "Meters")
      (equal (azr:geometry '((0 . "LINE") (10 0.0 0.0 0.0) (11 0.0 0.0 0.0)) 0.000001) "SHORT_LINE")
      (null (azr:geometry '((0 . "LINE") (10 0.0 0.0 0.0) (11 1.0 0.0 0.0)) 0.000001))
      (equal (azr:geometry '((0 . "CIRCLE") (40 . 0.0)) 0.000001) "SMALL_RADIUS")
      (equal (azr:linekey '((10 0.0 0.0 0.0) (11 1.0 0.0 0.0)))
             (azr:linekey '((10 1.0 0.0 0.0) (11 0.0 0.0 0.0))) 0.0)
      (equal (azr:inc "LINE" '(("LINE" . 1))) '(("LINE" . 2)))))
  (setq passed 0)
  (foreach result tests (if result (setq passed (1+ passed))))
  (princ (strcat "\nAZ-REGEN self-tests: " (itoa passed) "/" (itoa (length tests))))
  (princ))

(princ "\nAZ-REGEN loaded. Commands: AZREGEN, AZREGENFIND, AZREGENTEST.")
(princ)
