package edu.market;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.NullAndEmptySource;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

class Lab4BoundaryTest {
    @ParameterizedTest
    @NullAndEmptySource
    @ValueSource(strings = {"Ab1!", "abcdefgh1!", "ABCDEFGH1!", "Abcdefgh!", "Abcdefgh1", "A1!中文中文中文中文中文中文中文中文中文中文中文中文中文"})
    void rejectsInvalidPassword(String value) {
        assertThrows(BusinessException.class, () -> AccountService.validatePassword(value));
    }

    @ParameterizedTest
    @ValueSource(strings = {"Valid123!", "Aa1!aaaa", "Aa1!中文中文", "Aa1!aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"})
    void acceptsValidPassword(String value) {
        assertDoesNotThrow(() -> AccountService.validatePassword(value));
    }

    @Test
    void geoBoundaries() {
        assertDoesNotThrow(() -> Geo.validate(90.0, 180.0));
        assertDoesNotThrow(() -> Geo.validate(-90.0, -180.0));
        assertDoesNotThrow(() -> Geo.validate(null, null));
        assertThrows(BusinessException.class, () -> Geo.validate(90.01, 0.0));
        assertThrows(BusinessException.class, () -> Geo.validate(0.0, 180.01));
        assertThrows(BusinessException.class, () -> Geo.validate(null, 0.0));
        assertThrows(BusinessException.class, () -> Geo.validate(0.0, null));
        assertThrows(BusinessException.class, () -> Geo.validate(Double.NaN, 0.0));
        assertThrows(BusinessException.class, () -> Geo.validate(0.0, Double.POSITIVE_INFINITY));
        assertNull(Geo.distance(null, null, 0.0, 0.0));
        assertEquals(0.0, Geo.distance(32.0, 118.0, 32.0, 118.0));
    }
}
