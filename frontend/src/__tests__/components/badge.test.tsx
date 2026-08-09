/**
 * badge.test.tsx
 * Tests for the Badge component.
 */
import * as React from "react";
import { render, screen } from "@testing-library/react";
import { Badge } from "@/components/ui/badge";

describe("Badge", () => {
  it("renders text content", () => {
    render(<Badge>Low Risk</Badge>);
    expect(screen.getByText("Low Risk")).toBeInTheDocument();
  });

  it("accepts className", () => {
    render(<Badge className="custom-class">Test</Badge>);
    expect(screen.getByText("Test")).toHaveClass("custom-class");
  });
});
