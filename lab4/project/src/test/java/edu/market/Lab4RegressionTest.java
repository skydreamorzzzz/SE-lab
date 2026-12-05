package edu.market;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;

class Lab4RegressionTest {
    @Test
    void invalidDistanceMustNotBecomeZero() {
        assertThrows(BusinessException.class, () -> Geo.distance(Double.NaN, 0.0, 0.0, 0.0));
    }

    @Test
    void nullMediaNameIsBusinessError() {
        MediaService media = new MediaService(mock(AccountService.class), mock(MediaRepository.class),
                mock(ProductRepository.class), mock(ProductService.class), "target/test-media");
        assertThrows(BusinessException.class, () -> media.metadata(null, null));
    }

    @Test
    void nullMediaFileIsBusinessError() {
        MediaService media = new MediaService(mock(AccountService.class), mock(MediaRepository.class),
                mock(ProductRepository.class), mock(ProductService.class), "target/test-media");
        assertThrows(BusinessException.class, () -> media.resource(null));
    }
}
