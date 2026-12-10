import "@testing-library/jest-dom";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../components/common/UI";
import LandingPage from "../pages/LandingPage";

describe("RESQ AI Frontend Components", () => {
  it("renders landing page hero, tagline, and 7 agents", () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/One Network\./i)).toBeInTheDocument();
    expect(screen.getByText(/Seven Specialized AI Agents/i)).toBeInTheDocument();
    expect(screen.getByText(/Weather Intelligence/i)).toBeInTheDocument();
    expect(screen.getByText(/Central Orchestrator/i)).toBeInTheDocument();
  });

  it("renders formatted status badges", () => {
    render(<StatusBadge value="awaiting_approval" />);
    expect(screen.getByText("awaiting approval")).toBeInTheDocument();
  });
});
