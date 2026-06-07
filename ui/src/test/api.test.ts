import { describe, it, expect, vi, beforeEach } from "vitest";

const mockPost = vi.fn();
const mockPut = vi.fn();
const mockGet = vi.fn();

vi.mock("@/api/client", () => ({
  default: {
    post: (...args: unknown[]) => mockPost(...args),
    put: (...args: unknown[]) => mockPut(...args),
    get: (...args: unknown[]) => mockGet(...args),
  },
  setTokens: vi.fn(),
  clearTokens: vi.fn(),
  setLogoutHandler: vi.fn(),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

describe("auth API", () => {
  it("login sends correct payload", async () => {
    const fakeResp = {
      data: { access_token: "abc", refresh_token: "def" },
    };
    mockPost.mockResolvedValue(fakeResp);

    const { login } = await import("@/api/auth");
    const result = await login({ email: "a@b.com", password: "x" });

    expect(mockPost).toHaveBeenCalledWith("/auth/login", {
      email: "a@b.com",
      password: "x",
    });
    expect(result).toEqual(fakeResp.data);
  });

  it("signup sends correct payload", async () => {
    const fakeResp = { data: { id: "1", email: "a@b.com" } };
    mockPost.mockResolvedValue(fakeResp);

    const { signup } = await import("@/api/auth");
    const result = await signup({
      email: "a@b.com",
      password: "x",
      full_name: "A",
    });

    expect(mockPost).toHaveBeenCalledWith("/auth/signup", {
      email: "a@b.com",
      password: "x",
      full_name: "A",
    });
    expect(result).toEqual(fakeResp.data);
  });

  it("getProfile calls GET /auth/me", async () => {
    const fakeResp = { data: { id: "1", email: "a@b.com" } };
    mockGet.mockResolvedValue(fakeResp);

    const { getProfile } = await import("@/api/auth");
    const result = await getProfile();

    expect(mockGet).toHaveBeenCalledWith("/auth/me");
    expect(result).toEqual(fakeResp.data);
  });

  it("updateProfile calls PUT /auth/me", async () => {
    const fakeResp = { data: { id: "1", full_name: "Updated" } };
    mockPut.mockResolvedValue(fakeResp);

    const { updateProfile } = await import("@/api/auth");
    const result = await updateProfile({
      current_password: "old",
      full_name: "Updated",
    });

    expect(mockPut).toHaveBeenCalledWith("/auth/me", {
      current_password: "old",
      full_name: "Updated",
    });
    expect(result).toEqual(fakeResp.data);
  });

  it("uploadAvatar sends FormData", async () => {
    const fakeResp = { data: { avatar_url: "/uploads/avatars/x.jpg" } };
    mockPost.mockResolvedValue(fakeResp);

    const { uploadAvatar } = await import("@/api/auth");
    const file = new File(["test"], "test.png", { type: "image/png" });
    const result = await uploadAvatar(file);

    expect(mockPost).toHaveBeenCalledWith(
      "/auth/me/avatar",
      expect.any(FormData),
      { headers: { "Content-Type": "multipart/form-data" } },
    );
    expect(result).toEqual(fakeResp.data);
  });
});

describe("books API", () => {
  it("getBooks calls GET /books", async () => {
    const fakeResp = { data: { items: [], total: 0 } };
    mockGet.mockResolvedValue(fakeResp);

    const { getBooks } = await import("@/api/books");
    const result = await getBooks({});

    expect(mockGet).toHaveBeenCalledWith("/books", { params: {} });
    expect(result).toEqual(fakeResp.data);
  });
});
