import VerifyDeletionGauge
set_option format.width 160
set_option pp.universes true
#check @Project.StableIdDeletion.physicalDelete
#print axioms Project.StableIdDeletion.physicalDelete
#print Project.StableIdDeletion.physicalDelete
#check @Project.StableIdDeletion.physicalDelete_incoming
#print axioms Project.StableIdDeletion.physicalDelete_incoming
#check @Project.StableIdDeletion.physicalDelete_outgoing
#print axioms Project.StableIdDeletion.physicalDelete_outgoing
#check @Project.StableIdDeletion.physicalDelete_bias
#print axioms Project.StableIdDeletion.physicalDelete_bias
#check @Project.StableIdDeletion.physicalDelete_clock
#print axioms Project.StableIdDeletion.physicalDelete_clock
#check @Project.StableIdDeletion.physicalDelete_metadata
#print axioms Project.StableIdDeletion.physicalDelete_metadata
#check @Project.StableIdDeletion.survivor_strict_order
#print axioms Project.StableIdDeletion.survivor_strict_order
#check @Project.StableIdDeletion.survivor_ne_removed
#print axioms Project.StableIdDeletion.survivor_ne_removed
#check @Project.StableIdDeletion.every_other_position_survives
#print axioms Project.StableIdDeletion.every_other_position_survives
#check @Project.StableIdDeletion.survivor_ids_injective
#print axioms Project.StableIdDeletion.survivor_ids_injective
#check @Project.StableIdDeletion.removed_id_absent
#print axioms Project.StableIdDeletion.removed_id_absent
#check @Project.StableIdDeletion.survivor_ids_exact
#print axioms Project.StableIdDeletion.survivor_ids_exact
#check @Project.StableIdDeletion.physicalDelete_variance
#print axioms Project.StableIdDeletion.physicalDelete_variance
#check @Project.StableIdDeletion.physicalDelete_ages
#print axioms Project.StableIdDeletion.physicalDelete_ages
#check @Project.StableIdDeletion.physicalDelete_natural_valid
#print axioms Project.StableIdDeletion.physicalDelete_natural_valid
#check @Project.StableIdDeletion.physicalDelete_source_valid
#print axioms Project.StableIdDeletion.physicalDelete_source_valid
#check @Project.StableIdDeletion.physicalDelete_rowTranslate
#print axioms Project.StableIdDeletion.physicalDelete_rowTranslate
#check @Project.StableIdDeletion.locateId
#print axioms Project.StableIdDeletion.locateId
#print Project.StableIdDeletion.locateId
#check @Project.StableIdDeletion.locateId_spec
#print axioms Project.StableIdDeletion.locateId_spec
#check @Project.StableIdDeletion.locateId_unique
#print axioms Project.StableIdDeletion.locateId_unique
#check @Project.StableIdDeletion.locateId_of_position
#print axioms Project.StableIdDeletion.locateId_of_position
#check @Project.StableIdDeletion.locateId_rowTranslate
#print axioms Project.StableIdDeletion.locateId_rowTranslate
#check @Project.StableIdDeletion.deleteById
#print axioms Project.StableIdDeletion.deleteById
#print Project.StableIdDeletion.deleteById
#check @Project.StableIdDeletion.survivorTranslation
#print axioms Project.StableIdDeletion.survivorTranslation
#print Project.StableIdDeletion.survivorTranslation
#check @Project.StableIdDeletion.deleteById_of_position
#print axioms Project.StableIdDeletion.deleteById_of_position
#check @Project.StableIdDeletion.deleteById_natural_valid
#print axioms Project.StableIdDeletion.deleteById_natural_valid
#check @Project.StableIdDeletion.deleteById_source_valid
#print axioms Project.StableIdDeletion.deleteById_source_valid
#check @Project.StableIdDeletion.deleteById_removed_absent
#print axioms Project.StableIdDeletion.deleteById_removed_absent
#check @Project.StableIdDeletion.deleteById_rowTranslate
#print axioms Project.StableIdDeletion.deleteById_rowTranslate
#check @Project.StableIdDeletion.deleteById_survivor_alignment
#print axioms Project.StableIdDeletion.deleteById_survivor_alignment
#check @Project.DeletionEndpoints.rowCE
#print axioms Project.DeletionEndpoints.rowCE
#print Project.DeletionEndpoints.rowCE
#check @Project.DeletionEndpoints.meanCE
#print axioms Project.DeletionEndpoints.meanCE
#print Project.DeletionEndpoints.meanCE
#check @Project.DeletionEndpoints.batchMean
#print axioms Project.DeletionEndpoints.batchMean
#print Project.DeletionEndpoints.batchMean
#check @Project.DeletionEndpoints.fullContinuation
#print axioms Project.DeletionEndpoints.fullContinuation
#print Project.DeletionEndpoints.fullContinuation
#check @Project.DeletionEndpoints.recoveredBranch
#print axioms Project.DeletionEndpoints.recoveredBranch
#print Project.DeletionEndpoints.recoveredBranch
#check @Project.DeletionEndpoints.immediateRows
#print axioms Project.DeletionEndpoints.immediateRows
#print Project.DeletionEndpoints.immediateRows
#check @Project.DeletionEndpoints.recoveredRows
#print axioms Project.DeletionEndpoints.recoveredRows
#print Project.DeletionEndpoints.recoveredRows
#check @Project.DeletionEndpoints.immediateMeans
#print axioms Project.DeletionEndpoints.immediateMeans
#print Project.DeletionEndpoints.immediateMeans
#check @Project.DeletionEndpoints.recoveredMeans
#print axioms Project.DeletionEndpoints.recoveredMeans
#print Project.DeletionEndpoints.recoveredMeans
#check @Project.DeletionEndpoints.evaluation_size_positive
#print axioms Project.DeletionEndpoints.evaluation_size_positive
#check @Project.DeletionEndpoints.rowCE_translate
#print axioms Project.DeletionEndpoints.rowCE_translate
#check @Project.DeletionEndpoints.meanCE_eq_rowMean
#print axioms Project.DeletionEndpoints.meanCE_eq_rowMean
#check @Project.DeletionEndpoints.meanCE_translate
#print axioms Project.DeletionEndpoints.meanCE_translate
#check @Project.DeletionEndpoints.fullContinuation_translate
#print axioms Project.DeletionEndpoints.fullContinuation_translate
#check @Project.DeletionEndpoints.recoveredBranch_translate
#print axioms Project.DeletionEndpoints.recoveredBranch_translate
#check @Project.DeletionEndpoints.deleted_rowCE_translate
#print axioms Project.DeletionEndpoints.deleted_rowCE_translate
#check @Project.DeletionEndpoints.continued_rowCE_translate
#print axioms Project.DeletionEndpoints.continued_rowCE_translate
#check @Project.DeletionEndpoints.recovered_rowCE_translate
#print axioms Project.DeletionEndpoints.recovered_rowCE_translate
#check @Project.DeletionEndpoints.four_row_endpoints
#print axioms Project.DeletionEndpoints.four_row_endpoints
#check @Project.DeletionEndpoints.immediateRows_translate
#print axioms Project.DeletionEndpoints.immediateRows_translate
#check @Project.DeletionEndpoints.recoveredRows_translate
#print axioms Project.DeletionEndpoints.recoveredRows_translate
#check @Project.DeletionEndpoints.immediateMeans_translate
#print axioms Project.DeletionEndpoints.immediateMeans_translate
#check @Project.DeletionEndpoints.recoveredMeans_translate
#print axioms Project.DeletionEndpoints.recoveredMeans_translate
#check @Project.DeletionEndpoints.immediateMean_correct_reference
#print axioms Project.DeletionEndpoints.immediateMean_correct_reference
#check @Project.DeletionEndpoints.recoveredMean_correct_reference
#print axioms Project.DeletionEndpoints.recoveredMean_correct_reference
#check @Project.DeletionEndpoints.OriginalId
#print axioms Project.DeletionEndpoints.OriginalId
#print Project.DeletionEndpoints.OriginalId
#check @Project.DeletionEndpoints.recoveredById
#print axioms Project.DeletionEndpoints.recoveredById
#print Project.DeletionEndpoints.recoveredById
#check @Project.DeletionEndpoints.stableImmediateRows
#print axioms Project.DeletionEndpoints.stableImmediateRows
#print Project.DeletionEndpoints.stableImmediateRows
#check @Project.DeletionEndpoints.stableRecoveredRows
#print axioms Project.DeletionEndpoints.stableRecoveredRows
#print Project.DeletionEndpoints.stableRecoveredRows
#check @Project.DeletionEndpoints.stableImmediateMeans
#print axioms Project.DeletionEndpoints.stableImmediateMeans
#print Project.DeletionEndpoints.stableImmediateMeans
#check @Project.DeletionEndpoints.stableRecoveredMeans
#print axioms Project.DeletionEndpoints.stableRecoveredMeans
#print Project.DeletionEndpoints.stableRecoveredMeans
#check @Project.DeletionEndpoints.recoveredById_translate
#print axioms Project.DeletionEndpoints.recoveredById_translate
#check @Project.DeletionEndpoints.deletedById_rowCE_translate
#print axioms Project.DeletionEndpoints.deletedById_rowCE_translate
#check @Project.DeletionEndpoints.recoveredById_rowCE_translate
#print axioms Project.DeletionEndpoints.recoveredById_rowCE_translate
#check @Project.DeletionEndpoints.four_stableId_row_endpoints
#print axioms Project.DeletionEndpoints.four_stableId_row_endpoints
#check @Project.DeletionEndpoints.stableImmediateRows_translate
#print axioms Project.DeletionEndpoints.stableImmediateRows_translate
#check @Project.DeletionEndpoints.stableRecoveredRows_translate
#print axioms Project.DeletionEndpoints.stableRecoveredRows_translate
#check @Project.DeletionEndpoints.stableImmediateMeans_translate
#print axioms Project.DeletionEndpoints.stableImmediateMeans_translate
#check @Project.DeletionEndpoints.stableRecoveredMeans_translate
#print axioms Project.DeletionEndpoints.stableRecoveredMeans_translate
#check @Project.DeletionEndpoints.stableImmediateMean_correct_reference
#print axioms Project.DeletionEndpoints.stableImmediateMean_correct_reference
#check @Project.DeletionEndpoints.stableRecoveredMean_correct_reference
#print axioms Project.DeletionEndpoints.stableRecoveredMean_correct_reference
#check @Project.DeletionSource.epochBatchCount
#print axioms Project.DeletionSource.epochBatchCount
#print Project.DeletionSource.epochBatchCount
#check @Project.DeletionSource.recoverySteps
#print axioms Project.DeletionSource.recoverySteps
#print Project.DeletionSource.recoverySteps
#check @Project.DeletionSource.development_batch_count
#print axioms Project.DeletionSource.development_batch_count
#check @Project.DeletionSource.development_recovery_steps
#print axioms Project.DeletionSource.development_recovery_steps
#check @Project.DeletionSource.fixture_recovery_steps
#print axioms Project.DeletionSource.fixture_recovery_steps
#check @Project.DeletionSource.development_batch_starts
#print axioms Project.DeletionSource.development_batch_starts
#check @Project.DeletionSource.fixture_batch_starts
#print axioms Project.DeletionSource.fixture_batch_starts
#check @Project.DeletionSource.developmentBatchSize
#print axioms Project.DeletionSource.developmentBatchSize
#print Project.DeletionSource.developmentBatchSize
#check @Project.DeletionSource.development_batches_nonempty
#print axioms Project.DeletionSource.development_batches_nonempty
#check @Project.DeletionSource.development_batches_bounded
#print axioms Project.DeletionSource.development_batches_bounded
#check @Project.DeletionSource.development_last_batch
#print axioms Project.DeletionSource.development_last_batch
#check @Project.DeletionSource.branch_natural_valid
#print axioms Project.DeletionSource.branch_natural_valid
#check @Project.DeletionSource.branch_step_domain
#print axioms Project.DeletionSource.branch_step_domain
#check @Project.DeletionSource.branch_source_valid
#print axioms Project.DeletionSource.branch_source_valid
#check @Project.DeletionSource.branch_next_steps_admitted
#print axioms Project.DeletionSource.branch_next_steps_admitted
#check @Project.DeletionSource.branch_metadata
#print axioms Project.DeletionSource.branch_metadata
#check @Project.DeletionSource.four_endpoint_means
#print axioms Project.DeletionSource.four_endpoint_means
#check @Project.DeletionSource.EndpointInvariance
#print axioms Project.DeletionSource.EndpointInvariance
#print Project.DeletionSource.EndpointInvariance
#check @Project.DeletionSource.all_id_effects
#print axioms Project.DeletionSource.all_id_effects
#check @Project.DeletionSource.dg2_finite_natural
#print axioms Project.DeletionSource.dg2_finite_natural
#check @Project.DeletionSource.dg2_finite_source
#print axioms Project.DeletionSource.dg2_finite_source
#check @Project.DeletionSource.dg2_two_epoch_endpoint
#print axioms Project.DeletionSource.dg2_two_epoch_endpoint
