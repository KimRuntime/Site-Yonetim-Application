/*
Name(s) Surname(s) : Ayhan Yakan, Mustafa Ege Türker, Nazife Kaya
Student No(s)#     : 241805017, 241805034, 241805082
General Comments   : Sprint 2 acceptance tests using the unchanged Sprint 1 Aydın fixture.
*/
package tr.edu.adu.cse305.siteyonetim.service;

import org.junit.jupiter.api.Test;
import tr.edu.adu.cse305.siteyonetim.DemoApplication;
import tr.edu.adu.cse305.siteyonetim.domain.*;
import tr.edu.adu.cse305.siteyonetim.repository.InMemorySiteRepository;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.YearMonth;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class Sprint2AcceptanceTest {
    private final InMemorySiteRepository repo = new InMemorySiteRepository();
    private final SiteManagementController app = new SiteManagementController(repo);
    private final ResidentialSite site = new DemoDataSeeder().seedAydinComplex(app);
    private final LocalDate on = LocalDate.of(2026, 12, 29);
    private final Person manager = site.getActiveManager(on).orElseThrow();
    private final Person resident = repo.findPersonByFullName("Ayşe Kaya").orElseThrow();
    private final YearMonth dec = YearMonth.of(2026, 12);
    private final BigDecimal fee = new BigDecimal("1000.00");

    @Test void us14_skipsExistingIncludesVacantAndRepeatsSafely() {
        var first = app.generateMonthlyCharges(manager, site, dec, fee, on, true, on);
        assertEquals(59, first.created().size());
        assertEquals(List.of("A-12"), first.skipped());
        assertEquals(0, first.excluded());
        var repeat = app.generateMonthlyCharges(manager, site, dec, BigDecimal.TEN, on, true, on);
        assertEquals(0, repeat.created().size());
        assertEquals(60, repeat.skipped().size());
        assertEquals(new BigDecimal("60000.00"), app.getPeriodSummary(manager, site, dec, on).charged());
    }

    @Test void us14_excludesVacanciesAndKeepsOneChargePerUnitEvenWithCoResidents() {
        var b05 = site.findBlock("B").orElseThrow().findUnit(5).orElseThrow();
        app.recordResidency(manager, b05, resident, on, on, on);
        var batch = app.generateMonthlyCharges(manager, site, dec, fee, on, false, on);
        assertEquals(List.of("B-05", "C-03"), batch.created());
        assertEquals(57, batch.excluded());
        assertEquals(List.of("A-12"), batch.skipped());
    }

    @Test void us14_badAmountsDoNotWriteAnyCharge() {
        for (var invalid : List.of("0", "-1", "0.001", "10000000000.00")) {
            assertThrows(DomainValidationException.class, () ->
                    app.generateMonthlyCharges(manager, site, dec, new BigDecimal(invalid), on, true, on));
        }
        assertEquals(fee, app.getPeriodSummary(manager, site, dec, on).charged());
    }

    @Test void us19_countsEachChargeOnceAndIncludesBothPartialPayments() {
        var nov = app.getPeriodSummary(manager, site, dec.minusMonths(1), on);
        assertEquals(new BigDecimal("3000.00"), nov.charged());
        assertEquals(new BigDecimal("1300.00"), nov.collected());
        assertEquals(new BigDecimal("1700.00"), nov.outstanding());
        assertEquals(1, nov.unresolved());
        assertEquals(fee, app.getPeriodSummary(manager, site, dec, on).outstanding());
    }

    @Test void us19_emptyMonthAndCurrentRequestStatusAreIndependent() {
        var request = app.listMaintenanceRequests(manager, site, null, null, on).getFirst();
        app.updateMaintenanceRequestStatus(manager, request, RequestStatus.IN_PROGRESS, on);
        var next = dec.plusMonths(1);
        var empty = app.getPeriodSummary(manager, site, next, on);
        assertEquals(new BigDecimal("0.00"), empty.charged());
        assertEquals(empty.charged(), empty.collected());
        assertEquals(empty.charged(), empty.outstanding());
        assertEquals(1, empty.unresolved());
        app.updateMaintenanceRequestStatus(manager, request, RequestStatus.RESOLVED, on);
        assertEquals(0, app.getPeriodSummary(manager, site, next, on).unresolved());
    }

    @Test void us09_updatesOnlyContactAndRejectsInvalidEmailAtomically() {
        var before = resident.getResidencies();
        app.editContact(manager, site, resident, " 123 ", " new@example.com ", on);
        assertThrows(DomainValidationException.class, () ->
                app.editContact(manager, site, resident, "999", "invalid", on));
        assertEquals("123", resident.getTelephone());
        assertEquals("new@example.com", resident.getEmail());
        assertEquals("Ayşe Kaya", resident.getFullName());
        assertEquals(before, resident.getResidencies());
        assertTrue(resident.residesIn(before.getFirst().getUnit(), on));
    }

    @Test void us09_malformedEmailCannotChangeEitherContactField() {
        var phone = resident.getTelephone();
        var email = resident.getEmail();
        for (String invalid : List.of("bad@example..com", "bad@-example.com", "bad@example-.com",
                "bad@exam_ple.com", "bad@example.c", "bad@example.123", "bad@example.com.",
                "bad@" + "a".repeat(64) + ".com", "bad@@example.com", "a..b@example.com",
                ".bad@example.com", "bad.@example.com", "two words@example.com",
                "bad@[256.0.0.1]", "bad@[01.2.3.4]", "bad@[1::2::3]", "bad@[hostname]")) {
            assertThrows(DomainValidationException.class, () ->
                    app.editContact(manager, site, resident, "999", invalid, on), invalid);
            assertEquals(phone, resident.getTelephone(), invalid);
            assertEquals(email, resident.getEmail(), invalid);
        }
    }

    @Test void us09_validContactsAreTrimmedAndMayBeCleared() {
        for (String email : List.of("ayse.kaya+dues@sub-site.example.org", "A_B@example.test",
                "ayse@örnek.tr", "ayse@localhost", "ayse@[127.0.0.1]", "ayse@[::1]",
                "\"a@b\"@example.org", "a".repeat(242) + "@example.com", "")) {
            app.editContact(manager, site, resident, " 456 ", " \u00a0" + email + "\u00a0 ", on);
            assertEquals("456", resident.getTelephone());
            assertEquals(email, resident.getEmail());
        }
    }

    @Test void us09_lengthErrorsLeaveTheOriginalPairIntact() {
        var phone = resident.getTelephone();
        var email = resident.getEmail();
        assertThrows(DomainValidationException.class, () -> app.editContact(manager, site, resident,
                "456", "a".repeat(243) + "@example.com", on));
        assertThrows(DomainValidationException.class, () -> app.editContact(manager, site, resident,
                "9".repeat(31), "valid@example.com", on));
        assertEquals(phone, resident.getTelephone());
        assertEquals(email, resident.getEmail());
    }

    @Test void us09_unlinkedPersonCanBeEditedButOtherComplexIsOutsideScope() {
        var target = app.registerPerson("New person", "", "");
        app.editContact(manager, site, target, "123", "", on);
        var other = app.registerSite("Other", "Elsewhere");
        app.assignManager(other, target, on, null);
        assertThrows(UnauthorizedActionException.class, () ->
                app.editContact(manager, site, target, "456", "", on));
        assertEquals("123", target.getTelephone());
    }

    @Test void us09_us14_us19_rejectFormerManagersAndResidents() {
        for (var actor : List.of(resident, repo.findPersonByFullName("Canan Öztürk").orElseThrow())) {
            assertThrows(UnauthorizedActionException.class, () ->
                    app.generateMonthlyCharges(actor, site, dec, fee, on, true, on));
            assertThrows(UnauthorizedActionException.class, () -> app.getPeriodSummary(actor, site, dec, on));
            assertThrows(UnauthorizedActionException.class, () ->
                    app.editContact(actor, site, resident, "123", "", on));
        }
    }

    @Test void us27_demoExercisesSprint2OnTopOfExistingLedger() {
        var buffer = new ByteArrayOutputStream();
        var original = System.out;
        try (var out = new PrintStream(buffer, true, StandardCharsets.UTF_8)) {
            System.setOut(out);
            DemoApplication.main(new String[0]);
        } finally {
            System.setOut(original);
        }
        var output = buffer.toString(StandardCharsets.UTF_8);
        assertTrue(output.contains("B-05"));
        assertTrue(output.contains("Created: 2"));
        assertTrue(output.contains("1300.00"));
        assertTrue(output.contains("updated@example.com"));
    }
}
