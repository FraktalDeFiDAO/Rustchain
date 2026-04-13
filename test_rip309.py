#!/usr/bin/env python3
"""
RIP-309 Phase 1: Fingerprint Check Rotation Tests
==================================================

Tests for 4-of-6 fingerprint check rotation per epoch.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'node'))

from rip_200_round_robin_1cpu1vote import (
    ALL_FINGERPRINT_CHECKS,
    ACTIVE_CHECKS_PER_EPOCH,
    generate_measurement_nonce,
    select_active_checks,
    calculate_effective_fingerprint_score,
    log_active_check_set,
    get_epoch_seed_for_rip309,
)


def test_all_checks_defined():
    """Test that we have exactly 6 fingerprint checks defined."""
    print("\n[Test] All fingerprint checks defined")
    assert len(ALL_FINGERPRINT_CHECKS) == 6, f"Expected 6 checks, got {len(ALL_FINGERPRINT_CHECKS)}"
    expected = ['clock_drift', 'cache_timing', 'simd_bias', 'thermal_drift', 'instruction_jitter', 'anti_emulation']
    for check in expected:
        assert check in ALL_FINGERPRINT_CHECKS, f"Missing check: {check}"
    print(f"  ✅ All 6 checks defined: {ALL_FINGERPRINT_CHECKS}")


def test_nonce_generation():
    """Test nonce generation from block hash."""
    print("\n[Test] Nonce generation")
    block_hash = b"test_block_hash_123456789012345678901234567890123"
    nonce = generate_measurement_nonce(block_hash)
    
    # Nonce should be 32 bytes (SHA-256)
    assert len(nonce) == 32, f"Expected 32 bytes, got {len(nonce)}"
    
    # Same block hash should produce same nonce
    nonce2 = generate_measurement_nonce(block_hash)
    assert nonce == nonce2, "Nonce should be deterministic"
    
    # Different block hash should produce different nonce
    different_hash = b"different_block_hash_123456789012345678901234567890"
    nonce3 = generate_measurement_nonce(different_hash)
    assert nonce != nonce3, "Different hashes should produce different nonces"
    
    print(f"  ✅ Nonce generation is deterministic and unique")
    print(f"  📊 Nonce example: {nonce.hex()[:16]}...")


def test_active_check_selection():
    """Test that 4 of 6 checks are selected deterministically."""
    print("\n[Test] Active check selection")
    
    block_hash = b"test_block_hash_for_epoch_12345678901234567890123456789012"
    nonce = generate_measurement_nonce(block_hash)
    active = select_active_checks(nonce)
    
    # Should select exactly 4 checks
    assert len(active) == ACTIVE_CHECKS_PER_EPOCH, f"Expected {ACTIVE_CHECKS_PER_EPOCH} active checks, got {len(active)}"
    
    # All active checks should be from the full set
    assert active.issubset(set(ALL_FINGERPRINT_CHECKS)), "Active checks must be subset of all checks"
    
    # Same nonce should produce same selection
    active2 = select_active_checks(nonce)
    assert active == active2, "Selection should be deterministic"
    
    print(f"  ✅ Selected {len(active)} active checks: {sorted(list(active))}")
    print(f"  📊 Inactive checks: {sorted(set(ALL_FINGERPRINT_CHECKS) - active)}")


def test_rotation_across_epochs():
    """Test that different epochs produce different active check sets."""
    print("\n[Test] Rotation across epochs")
    
    selections = []
    for epoch in range(10):
        seed = get_epoch_seed_for_rip309(epoch)
        nonce = generate_measurement_nonce(seed)
        active = select_active_checks(nonce)
        selections.append((epoch, sorted(list(active))))
    
    # Print selections
    print("  📊 Active check sets across epochs:")
    for epoch, checks in selections:
        print(f"     Epoch {epoch}: {checks}")
    
    # Check that selections vary (not all the same)
    unique_selections = set(tuple(s[1]) for s in selections)
    print(f"  📊 Unique selections: {len(unique_selections)}/10")
    
    # With 6 choose 4 = 15 possible combinations, we expect variation
    assert len(unique_selections) > 1, "Expected variation in selections across epochs"
    print("  ✅ Selections vary across epochs (rotation working)")


def test_effective_score_calculation():
    """Test effective fingerprint score based on active checks."""
    print("\n[Test] Effective fingerprint score calculation")
    
    # Test case 1: All active checks pass
    fingerprint_checks = {
        'clock_drift': {'passed': True},
        'cache_timing': {'passed': True},
        'simd_bias': {'passed': True},
        'thermal_drift': {'passed': True},
        'instruction_jitter': {'passed': True},
        'anti_emulation': {'passed': True},
    }
    active = {'clock_drift', 'cache_timing', 'simd_bias', 'thermal_drift'}
    score, details = calculate_effective_fingerprint_score(fingerprint_checks, active)
    
    assert score == 1.0, f"Expected 1.0 when all active checks pass, got {score}"
    print(f"  ✅ All active checks pass -> score={score}")
    
    # Test case 2: One active check fails
    fingerprint_checks['clock_drift'] = {'passed': False}
    score, details = calculate_effective_fingerprint_score(fingerprint_checks, active)
    
    assert score == 0.0, f"Expected 0.0 when any active check fails, got {score}"
    print(f"  ✅ One active check fails -> score={score}")
    
    # Test case 3: Inactive check fails (should not affect score)
    fingerprint_checks['clock_drift'] = {'passed': True}
    fingerprint_checks['anti_emulation'] = {'passed': False}  # Not in active set
    score, details = calculate_effective_fingerprint_score(fingerprint_checks, active)
    
    assert score == 1.0, f"Expected 1.0 when only inactive check fails, got {score}"
    print(f"  ✅ Inactive check fails (anti_emulation) -> score={score} (not counted)")
    
    # Verify details structure
    assert 'all_checks' in details
    assert 'active_set' in details
    assert 'active_status' in details
    assert 'inactive_checks' in details
    print(f"  ✅ Details structure is correct")


def test_legacy_boolean_format():
    """Test compatibility with legacy boolean fingerprint format."""
    print("\n[Test] Legacy boolean format compatibility")
    
    fingerprint_checks = {
        'clock_drift': True,
        'cache_timing': False,
        'simd_bias': True,
        'thermal_drift': True,
        'instruction_jitter': True,
        'anti_emulation': True,
    }
    active = {'clock_drift', 'cache_timing', 'simd_bias', 'thermal_drift'}
    score, details = calculate_effective_fingerprint_score(fingerprint_checks, active)
    
    # cache_timing is False and in active set, so score should be 0
    assert score == 0.0, f"Expected 0.0 with legacy boolean format, got {score}"
    print(f"  ✅ Legacy boolean format handled correctly -> score={score}")


def test_epoch_seed_generation():
    """Test epoch seed generation for RIP-309."""
    print("\n[Test] Epoch seed generation")
    
    # Without block hash (fallback mode)
    seed1 = get_epoch_seed_for_rip309(100)
    seed2 = get_epoch_seed_for_rip309(100)
    assert seed1 == seed2, "Same epoch should produce same seed"
    
    seed3 = get_epoch_seed_for_rip309(101)
    assert seed1 != seed3, "Different epochs should produce different seeds"
    
    print(f"  ✅ Epoch seed is deterministic: epoch 100 -> {seed1.hex()[:16]}...")
    print(f"  ✅ Different epochs produce different seeds")
    
    # With block hash (production mode)
    block_hash = b"x" * 32
    seed_with_hash = get_epoch_seed_for_rip309(100, block_hash)
    assert seed_with_hash == block_hash, "Should use provided block hash"
    print(f"  ✅ Block hash mode works correctly")


def run_all_tests():
    """Run all RIP-309 tests."""
    print("=" * 60)
    print("RIP-309 Phase 1: Fingerprint Check Rotation Tests")
    print("=" * 60)
    
    try:
        test_all_checks_defined()
        test_nonce_generation()
        test_active_check_selection()
        test_rotation_across_epochs()
        test_effective_score_calculation()
        test_legacy_boolean_format()
        test_epoch_seed_generation()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        return True
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n💥 ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
