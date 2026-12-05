package edu.market;

import java.math.BigDecimal;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.transaction.annotation.Transactional;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(properties = "spring.datasource.url=jdbc:h2:mem:lab4integration;DB_CLOSE_DELAY=-1")
@Transactional
class Lab4IntegrationTest {
    @Autowired
    private AccountService accounts;
    @Autowired
    private AccountRepository accountStore;
    @Autowired
    private PasswordEncoder encoder;
    @Autowired
    private ProductService products;
    @Autowired
    private TradingService trading;
    @Autowired
    private ReviewService reviews;
    @Autowired
    private FinanceService finance;
    @Autowired
    private SettlementRepository settlements;
    @Autowired
    private ActivityRepository activities;

    @Test
    void accountProductTradingReviewFinanceAndAuditWorkTogether() {
        accounts.register("lab4buyer", "Valid123!", "BUYER");
        accounts.register("lab4seller", "Valid123!", "SELLER");
        accountStore.save(new Account("lab4admin", encoder.encode("Valid123!"), "ADMIN"));
        accounts.profile("lab4buyer", "实验四买家", "南京大学宿舍");
        Product input = new Product();
        input.setName("实验四相机");
        input.setDescription("功能完好配件齐全");
        input.setCategory("数码电子/相机");
        input.setConditionLabel("9成新");
        input.setImageUrl("/images/sample.svg");
        input.setMinPrice(new BigDecimal("120.00"));
        input.setMaxPrice(new BigDecimal("150.00"));
        Product product = products.save("lab4seller", null, input);
        trading.inventory("lab4seller", product.getId(), 1);
        products.submit("lab4seller", product.getId());
        products.audit("lab4admin", product.getId(), true, "审核通过");
        PurchaseOrder order = trading.buy("lab4buyer", product.getId(), 1, product.getMinPrice(), "lab4-order-0001");
        assertEquals(0, product.getStock());
        trading.action("lab4buyer", order.getId(), "pay");
        trading.action("lab4seller", order.getId(), "ship");
        trading.action("lab4buyer", order.getId(), "receive");
        assertEquals(OrderStatus.COMPLETED, order.getStatus());
        reviews.submit("lab4buyer", order.getId(), 5, "商品完好");
        assertEquals(5.0, product.getRatingScore());
        assertTrue(settlements.findByOrderId(order.getId()).isPresent());
        finance.request("lab4buyer", order.getId(), "申请退货");
        finance.decide("lab4seller", order.getId(), true, "同意退货");
        finance.returnGoods("lab4buyer", order.getId(), "SF-LAB4-001");
        finance.receivedReturn("lab4seller", order.getId());
        assertEquals(OrderStatus.REFUNDED, order.getStatus());
        assertEquals(1, product.getStock());
        assertTrue(settlements.findByOrderId(order.getId()).orElseThrow().getReversed());
        assertTrue(activities.count() >= 10);
    }
}
