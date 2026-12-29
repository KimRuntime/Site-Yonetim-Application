/*
Name(s) Surname(s) : Ayhan Yakan, Mustafa Ege Türker, Nazife Kaya
Student No(s)#     : 241805017, 241805034, 241805082
General Comments   : Person domain entity with contact validation and independent resident/manager role queries (D03, BR07). GRASP: Information Expert.
*/
package tr.edu.adu.cse305.siteyonetim.domain;

import java.net.URI;
import java.net.URISyntaxException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Represents a physical person who may hold independent resident and/or manager assignments (D03, BR07).
 * <p><b>GRASP Information Expert:</b> Knows its active residencies and managed sites on any date.</p>
 */
public class Person {
    // US09 mirrors the optional Django EmailField, including quoted names and address literals.
    private static final Pattern EMAIL_PADDING = Pattern.compile("(?U)\\A[\\s\\x1c-\\x1f]+|[\\s\\x1c-\\x1f]+\\z");
    private static final String ATOM = "[-!#$%&'*+/=?^_\\x60{}|~0-9a-z]+";
    private static final Pattern MAILBOX = Pattern.compile(
            ATOM + "(?:\\." + ATOM + ")*|\"(?:[\\x01-\\x08\\x0b\\x0c\\x0e-\\x1f!#-\\x5b\\x5d-\\x7f]"
                    + "|\\\\[\\x01-\\x09\\x0b\\x0c\\x0e-\\x7f])*\"",
            Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE);
    private static final String LETTERS = "a-zA-Z\\x{a1}-\\x{ffff}";
    private static final Pattern DOMAIN = Pattern.compile(
            "(?:(?!-)[" + LETTERS + "0-9-]{1,63}(?<!-)\\.)+"
                    + "(?!-)(?:[" + LETTERS + "-]{2,63}|xn--[a-zA-Z0-9]{1,59})(?<!-)",
            Pattern.CASE_INSENSITIVE);
    private static final String OCTET = "(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])";
    private static final Pattern IPV4 = Pattern.compile(OCTET + "(?:\\." + OCTET + "){3}");

    private final String fullName;
    private String telephone;
    private String email;
    private final List<Residency> residencies = new ArrayList<>();
    private final List<ManagementAssignment> managementAssignments = new ArrayList<>();

    public Person(String fullName, String telephone, String email) {
        if (fullName == null || fullName.trim().isEmpty()) {
            throw new DomainValidationException("D03", "Full name is required.");
        }
        this.fullName = fullName.trim();
        updateContactDetails(telephone, email);
    }

    private static String normalizeText(String value) {
        return value == null ? "" : value.trim();
    }

    private static String validateEmail(String value) {
        String normalized = value == null ? "" : EMAIL_PADDING.matcher(value).replaceAll("");
        if (normalized.isEmpty()) {
            return normalized;
        }
        int at = normalized.lastIndexOf('@');
        if (normalized.codePointCount(0, normalized.length()) > 254 || at < 1
                || !MAILBOX.matcher(normalized.substring(0, at)).matches()
                || !validEmailDomain(normalized.substring(at + 1))) {
            throw new DomainValidationException("D03", "Invalid email format.");
        }
        return normalized;
    }

    private static boolean validEmailDomain(String domain) {
        if (!domain.startsWith("[") || !domain.endsWith("]")) {
            return domain.equals("localhost") || DOMAIN.matcher(domain).matches();
        }
        String address = domain.substring(1, domain.length() - 1);
        int lastColon = address.lastIndexOf(':');
        if (lastColon < 0) {
            return IPV4.matcher(address).matches();
        }
        if (!address.matches("[0-9a-fA-F:.]+")
                || (address.contains(".") && !IPV4.matcher(address.substring(lastColon + 1)).matches())) {
            return false;
        }
        // Parse the IPv6 syntax locally, without performing a DNS lookup.
        try {
            return new URI("//" + domain).getHost() != null;
        } catch (URISyntaxException invalidAddress) {
            return false;
        }
    }

    public String getFullName() {
        return fullName;
    }

    public String getTelephone() {
        return telephone;
    }

    public String getEmail() {
        return email;
    }

    public final void updateContactDetails(String telephone, String email) {
        String nextEmail = validateEmail(email);
        String nextPhone = normalizeText(telephone);
        if (nextPhone.codePointCount(0, nextPhone.length()) > 30) {
            throw new DomainValidationException("D03", "Contact field is too long.");
        }
        this.telephone = nextPhone;
        this.email = nextEmail;
    }

    void internalAddResidency(Residency residency) {
        residencies.add(residency);
    }

    void internalAddManagementAssignment(ManagementAssignment assignment) {
        managementAssignments.add(assignment);
    }

    public List<Residency> getResidencies() {
        return Collections.unmodifiableList(residencies);
    }

    public List<Residency> getActiveResidencies(LocalDate on) {
        return residencies.stream()
                .filter(r -> r.isActiveOn(on))
                .toList();
    }

    public boolean residesIn(Unit unit, LocalDate on) {
        if (unit == null) {
            return false;
        }
        return residencies.stream()
                .anyMatch(r -> r.getUnit().equals(unit) && r.isActiveOn(on));
    }

    public List<ManagementAssignment> getManagementAssignments() {
        return Collections.unmodifiableList(managementAssignments);
    }

    public boolean manages(ResidentialSite site, LocalDate on) {
        if (site == null) {
            return false;
        }
        return managementAssignments.stream()
                .anyMatch(a -> a.getSite().equals(site) && a.isActiveOn(on));
    }

    @Override
    public String toString() {
        return fullName;
    }
}
