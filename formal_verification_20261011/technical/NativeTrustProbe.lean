-- Isolated diagnostic, never imported by VerifyAll or any Project module.
-- It intentionally probes extra trust incurred by native evaluation.
theorem nativeProbe : (2 : Nat) + 2 = 4 := by decide +native
#print axioms nativeProbe

theorem kernelProbe : (2 : Nat) + 2 = 4 := by decide +kernel
#print axioms kernelProbe
