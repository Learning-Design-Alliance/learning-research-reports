(set-logic QF_UFBV)
(declare-const X (_ BitVec 5))
(assert (and (or (= X #b00000) (= X #b00001) (= X #b00010) (= X #b00011) (= X #b00101) (= X #b00111) (= X #b01011) (= X #b01111) (= X #b10111) (= X #b11111)) (= (bvand X #b01100) #b01000)))
(check-sat)
