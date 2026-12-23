import { expect, type Page, test } from "@playwright/test"
import type { PersidanganResponse } from "../src/client"

test.use({ storageState: { cookies: [], origins: [] } })

const pimpinan = {
  id: "f6bfa7c2-5720-4a8d-a1bc-3d2edcd531f1",
  email: "ketua@example.test",
  full_name: "Ketua Senat",
  is_active: true,
  is_superuser: false,
}

const sidang: PersidanganResponse = {
  id: 1,
  jenis: "Sidang Pleno",
  judul: "Penetapan Program Tahunan",
  agenda: "Membahas program kerja",
  tanggal: "2026-12-23T00:00:00+07:00",
  waktu_mulai: "09:00:00",
  waktu_berakhir: "11:00:00",
  tempat: "Ruang Senat",
  status: "terjadwal",
  id_pimpinan: pimpinan.id,
  users: pimpinan,
}

async function mockPersidangan(
  page: Page,
  permissions: string[],
  initial = [sidang],
  leaders = [pimpinan],
  initialListStatus = 200,
) {
  let records = initial
  const writes: Record<string, unknown>[] = []
  let listStatus = initialListStatus

  await page.addInitScript(() =>
    localStorage.setItem("access_token", "persidangan-test"),
  )
  await page.route("**/api/v1/**", async (route) => {
    const request = route.request()
    const path = new URL(request.url()).pathname
    const method = request.method()

    if (path === "/api/v1/user/me") {
      return route.fulfill({
        json: { email: "pengurus@example.test", full_name: "Pengurus Senat" },
      })
    }
    if (path === "/api/v1/manajemen-rbac/me") {
      return route.fulfill({
        json: {
          data: [
            {
              nama: "PERSIDANGAN",
              role_nama: "ADMIN",
              permission: permissions,
            },
          ],
          count: 1,
        },
      })
    }
    if (path === "/api/v1/persidangan/options") {
      return route.fulfill({
        json: { data: leaders, count: leaders.length },
      })
    }
    if (path === "/api/v1/persidangan/" && method === "GET") {
      if (listStatus !== 200) {
        return route.fulfill({
          status: listStatus,
          json: { detail: "Persidangan tidak dapat dimuat" },
        })
      }
      return route.fulfill({
        json: { data: records, count: records.length },
      })
    }
    if (path === "/api/v1/persidangan/" && method === "POST") {
      const body = request.postDataJSON()
      writes.push(body)
      const created = {
        ...body,
        id: 2,
        users: pimpinan,
      } as PersidanganResponse
      records = [...records, created]
      return route.fulfill({ json: created })
    }
    const match = path.match(/^\/api\/v1\/persidangan\/(\d+)$/)
    if (match && method === "GET") {
      return route.fulfill({
        json: records.find((item) => item.id === Number(match[1])),
      })
    }
    if (match && method === "PATCH") {
      const body = request.postDataJSON()
      writes.push(body)
      records = records.map((item) =>
        item.id === Number(match[1]) ? { ...item, ...body } : item,
      )
      return route.fulfill({
        json: records.find((item) => item.id === Number(match[1])),
      })
    }
    if (match && method === "DELETE") {
      records = records.filter((item) => item.id !== Number(match[1]))
      return route.fulfill({ json: { message: "Persidangan dihapus" } })
    }
    return route.fulfill({ status: 403, json: { detail: "Tidak diizinkan" } })
  })

  await page.goto("/persidangan")
  return {
    writes,
    setListStatus: (status: number) => {
      listStatus = status
    },
    setPermissions: (next: string[]) => {
      permissions.splice(0, permissions.length, ...next)
    },
  }
}

test("mencari, memfilter, dan membuka detail persidangan", async ({ page }) => {
  await mockPersidangan(
    page,
    ["READ"],
    [
      sidang,
      {
        ...sidang,
        id: 2,
        judul: "Rapat Evaluasi",
        jenis: "Rapat",
        status: "selesai",
        tanggal: "2026-12-24T00:00:00+07:00",
      },
    ],
  )

  await expect(page.getByRole("heading", { name: "Persidangan" })).toBeVisible()
  await expect(
    page.getByText("09:00 WIB sampai 11:00 WIB").first(),
  ).toBeVisible()
  await page.getByLabel("Cari persidangan").fill("Rapat Evaluasi")
  await expect(page.getByText("Rapat Evaluasi")).toBeVisible()
  await expect(page.getByText("Penetapan Program Tahunan")).toHaveCount(0)
  await page.getByRole("button", { name: "Reset filter" }).click()

  await page.getByRole("combobox", { name: "Status" }).click()
  await page.getByRole("option", { name: "Selesai" }).click()
  await expect(page.getByText("Rapat Evaluasi")).toBeVisible()
  await expect(page.getByText("Penetapan Program Tahunan")).toHaveCount(0)
  await page.getByRole("button", { name: "Reset filter" }).click()

  await page.getByRole("combobox", { name: "Jenis" }).click()
  await page.getByRole("option", { name: "Sidang Pleno" }).click()
  await expect(page.getByText("Penetapan Program Tahunan")).toBeVisible()
  await expect(page.getByText("Rapat Evaluasi")).toHaveCount(0)
  await page.getByRole("button", { name: "Reset filter" }).click()

  await page.getByLabel("Tanggal").fill("2026-12-23")
  await expect(page.getByText("Penetapan Program Tahunan")).toBeVisible()
  await expect(page.getByText("Rapat Evaluasi")).toHaveCount(0)
  await page.getByRole("button", { name: "Reset filter" }).click()

  await page.getByRole("button", { name: "Aksi untuk Rapat Evaluasi" }).click()
  await page.getByRole("menuitem", { name: "Lihat Detail" }).click()
  await expect(
    page.getByRole("heading", { name: "Detail Persidangan" }),
  ).toBeVisible()
  await expect(page.getByText("Belum dicatat")).toBeVisible()
})

test("validasi jadwal dan membuat persidangan", async ({ page }) => {
  const api = await mockPersidangan(page, ["CREATE", "READ"])
  await page.getByRole("button", { name: "Tambah Persidangan" }).click()
  const dialog = page.getByRole("dialog")

  await dialog.getByLabel("Jenis Persidangan").fill("Rapat Komisi")
  await dialog.getByLabel("Judul Persidangan").fill("Evaluasi Semester")
  await dialog.getByLabel("Tanggal").fill("2026-12-23")
  await dialog.getByLabel("Mulai (WIB)").fill("10:00")
  await dialog.getByLabel("Berakhir (WIB)").fill("10:00")
  await dialog.getByLabel("Tempat").fill("Ruang Senat")
  await dialog.getByRole("combobox", { name: "Pimpinan Sidang" }).click()
  await page.getByRole("option", { name: "Ketua Senat" }).click()
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(
    dialog.getByText("Waktu berakhir harus setelah waktu mulai"),
  ).toBeVisible()
  expect(api.writes).toHaveLength(0)

  await dialog.getByLabel("Berakhir (WIB)").fill("11:00")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(dialog).toHaveCount(0)
  expect(api.writes).toHaveLength(1)
  expect(api.writes[0]).toMatchObject({
    judul: "Evaluasi Semester",
    waktu_mulai: "10:00:00",
    waktu_berakhir: "11:00:00",
    id_pimpinan: pimpinan.id,
  })
  await expect(page.getByText("Evaluasi Semester")).toBeVisible()
})

test("tombol CRUD mengikuti izin", async ({ page }) => {
  const api = await mockPersidangan(page, ["READ"])
  await expect(
    page.getByRole("button", { name: "Tambah Persidangan" }),
  ).toHaveCount(0)
  await page
    .getByRole("button", { name: "Aksi untuk Penetapan Program Tahunan" })
    .click()
  await expect(
    page.getByRole("menuitem", { name: "Lihat Detail" }),
  ).toBeVisible()
  await expect(
    page.getByRole("menuitem", { name: "Edit Persidangan" }),
  ).toHaveCount(0)
  await expect(
    page.getByRole("menuitem", { name: "Hapus Persidangan" }),
  ).toHaveCount(0)

  api.setPermissions(["READ", "UPDATE"])
  await page.reload()
  await page
    .getByRole("button", { name: "Aksi untuk Penetapan Program Tahunan" })
    .click()
  await expect(
    page.getByRole("menuitem", { name: "Edit Persidangan" }),
  ).toBeVisible()
  await expect(
    page.getByRole("menuitem", { name: "Hapus Persidangan" }),
  ).toHaveCount(0)
  await expect(
    page.getByRole("button", { name: "Tambah Persidangan" }),
  ).toHaveCount(0)
})

test("mengubah satu field dan menghapus persidangan", async ({ page }) => {
  const api = await mockPersidangan(page, ["READ", "UPDATE", "DELETE"])
  const actions = page.getByRole("button", {
    name: "Aksi untuk Penetapan Program Tahunan",
  })
  await actions.click()
  await page.getByRole("menuitem", { name: "Edit Persidangan" }).click()
  const dialog = page.getByRole("dialog")
  await dialog.getByLabel("Tempat").fill("Ruang Rapat Utama")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(dialog).toHaveCount(0)
  expect(api.writes[0]).toEqual({ tempat: "Ruang Rapat Utama" })
  await expect(page.getByText("Ruang Rapat Utama")).toBeVisible()

  await page
    .getByRole("button", { name: "Aksi untuk Penetapan Program Tahunan" })
    .click()
  await page.getByRole("menuitem", { name: "Hapus Persidangan" }).click()
  await expect(
    page.getByRole("heading", { name: "Hapus Persidangan" }),
  ).toBeVisible()
  await page.getByRole("button", { name: "Hapus Persidangan" }).click()
  await expect(page.getByText("Belum ada persidangan")).toBeVisible()
  expect(api.writes).toHaveLength(1)
})

test("layout halaman tidak melebar pada layar ponsel", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 })
  await mockPersidangan(page, ["READ"])
  const widths = await page.evaluate(() => ({
    viewport: document.documentElement.clientWidth,
    content: document.documentElement.scrollWidth,
  }))
  expect(widths.content).toBeLessThanOrEqual(widths.viewport)
})

test("menjelaskan jika belum ada pimpinan aktif", async ({ page }) => {
  await mockPersidangan(page, ["CREATE", "READ"], [sidang], [])
  await page.getByRole("button", { name: "Tambah Persidangan" }).click()
  await expect(
    page.getByText(/Belum ada pimpinan aktif yang bisa dipilih/),
  ).toBeVisible()
  await page.getByRole("button", { name: "Tutup" }).click()
  await expect(page.getByRole("dialog")).toHaveCount(0)
})

test("pagination menampilkan seluruh jadwal", async ({ page }) => {
  const records = Array.from({ length: 11 }, (_, index) => ({
    ...sidang,
    id: index + 1,
    judul: `Sidang ${index + 1}`,
  }))
  await mockPersidangan(page, ["READ"], records)

  await expect(
    page.getByText(/Menampilkan 1.10 dari 11 persidangan/),
  ).toBeVisible()
  await expect(page.getByText("Sidang 1", { exact: true })).toBeVisible()
  await expect(page.getByText("Sidang 11", { exact: true })).toHaveCount(0)
  await page.getByRole("button", { name: "Halaman berikutnya" }).click()
  await expect(page.getByText("Sidang 11", { exact: true })).toBeVisible()
  await expect(page.getByText("Sidang 1", { exact: true })).toHaveCount(0)
})

test("403 saat memuat data tidak menghapus sesi dan retry berhasil", async ({
  page,
}) => {
  const api = await mockPersidangan(page, ["READ"], [sidang], [pimpinan], 403)
  await expect(
    page.getByText("Data persidangan tidak dapat dimuat. Coba muat ulang."),
  ).toBeVisible({ timeout: 15000 })
  expect(await page.evaluate(() => localStorage.getItem("access_token"))).toBe(
    "persidangan-test",
  )

  api.setListStatus(200)
  await page.getByRole("button", { name: "Coba Lagi" }).click()
  await expect(page.getByText("Penetapan Program Tahunan")).toBeVisible()
})

test("edit pimpinan historis nonaktif dan kosongkan teks memakai PATCH parsial", async ({
  page,
}) => {
  const historicalLeader = {
    ...pimpinan,
    id: "b4ce2a24-1d94-4337-aedb-c8536be8f3e4",
    full_name: "Mantan Ketua",
    is_active: false,
  }
  const record = {
    ...sidang,
    agenda: "Agenda terdahulu",
    hasil: "Hasil terdahulu",
    id_pimpinan: historicalLeader.id,
    users: historicalLeader,
  }
  const api = await mockPersidangan(page, ["READ", "UPDATE"], [record])

  await page.getByRole("button", { name: `Aksi untuk ${sidang.judul}` }).click()
  await page.getByRole("menuitem", { name: "Edit Persidangan" }).click()
  const dialog = page.getByRole("dialog")
  await expect(
    dialog.getByRole("combobox", { name: "Pimpinan Sidang" }),
  ).toContainText("Mantan Ketua")
  await dialog.getByLabel("Agenda").fill("")
  await dialog.getByLabel("Hasil Persidangan").fill("")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(dialog).toHaveCount(0)
  expect(api.writes[0]).toMatchObject({ agenda: null, hasil: null })
  expect(api.writes[0]).not.toHaveProperty("id_pimpinan")
})

test("tanggal WIB tetap konsisten dan tema dapat diganti", async ({
  browser,
}) => {
  const context = await browser.newContext({
    timezoneId: "America/Los_Angeles",
    storageState: { cookies: [], origins: [] },
  })
  const page = await context.newPage()
  await mockPersidangan(page, ["READ"])
  await expect(page.getByText(/23 Des 2026/)).toBeVisible()

  await page.getByTestId("theme-button").click()
  await page.getByTestId("dark-mode").click()
  await expect(page.locator("html")).toHaveClass(/dark/)
  await page.reload()
  await expect(page.locator("html")).toHaveClass(/dark/)
  await page.getByTestId("theme-button").click()
  await page.getByTestId("light-mode").click()
  await expect(page.locator("html")).not.toHaveClass(/dark/)
  await context.close()
})
