/**
 * utils.test.ts
 * Tests for formatting utilities.
 */
import {
  formatDate,
  formatRiskLevel,
  formatScore,
  formatPercent,
  formatGender,
  formatSessionStatus,
  getRiskLevelVariant,
} from "@/lib/utils/format";

describe("formatDate", () => {
  it("returns em-dash for null", () => {
    expect(formatDate(null)).toBe("—");
  });
  it("returns em-dash for undefined", () => {
    expect(formatDate(undefined)).toBe("—");
  });
  it("formats a valid ISO date string", () => {
    const result = formatDate("2024-01-15T10:30:00");
    expect(result).toContain("2024");
    expect(result).toContain("Jan");
  });
});

describe("formatRiskLevel", () => {
  it("formats low correctly", () => {
    expect(formatRiskLevel("low")).toBe("Low Risk");
  });
  it("formats medium correctly", () => {
    expect(formatRiskLevel("medium")).toBe("Medium Risk");
  });
  it("formats high correctly", () => {
    expect(formatRiskLevel("high")).toBe("High Risk");
  });
  it("returns em-dash for null", () => {
    expect(formatRiskLevel(null)).toBe("—");
  });
});

describe("getRiskLevelVariant", () => {
  it("low -> success", () => {
    expect(getRiskLevelVariant("low")).toBe("success");
  });
  it("medium -> warning", () => {
    expect(getRiskLevelVariant("medium")).toBe("warning");
  });
  it("high -> danger", () => {
    expect(getRiskLevelVariant("high")).toBe("danger");
  });
  it("null -> default", () => {
    expect(getRiskLevelVariant(null)).toBe("default");
  });
});

describe("formatScore", () => {
  it("formats number to 1 decimal", () => {
    expect(formatScore(42.567)).toBe("42.6");
  });
  it("returns em-dash for null", () => {
    expect(formatScore(null)).toBe("—");
  });
});

describe("formatPercent", () => {
  it("converts 0.754 to 75.4%", () => {
    expect(formatPercent(0.754)).toBe("75.4%");
  });
  it("returns em-dash for null", () => {
    expect(formatPercent(null)).toBe("—");
  });
});

describe("formatGender", () => {
  it("formats male", () => {
    expect(formatGender("male")).toBe("Male");
  });
  it("formats prefer_not_to_say", () => {
    expect(formatGender("prefer_not_to_say")).toBe("Prefer not to say");
  });
});

describe("formatSessionStatus", () => {
  it("formats in_progress", () => {
    expect(formatSessionStatus("in_progress")).toBe("In Progress");
  });
  it("formats completed", () => {
    expect(formatSessionStatus("completed")).toBe("Completed");
  });
});
