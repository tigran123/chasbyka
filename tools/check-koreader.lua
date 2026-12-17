-- Loaded only inside the disposable desktop KOReader profile used by make.
local UIManager = require("ui/uimanager")
UIManager:scheduleIn(1, function()
    local reader = assert(require("apps/reader/readerui").instance, "Book did not open")
    local doc = reader.document
    local view = doc._document
    local first_page, notes_page, chapters = nil, nil, 0
    for _, entry in ipairs(doc:getToc()) do
        if entry.title == "ОТ АВТОРА" then first_page = entry.page end
        if entry.title == "Примечания" then notes_page = entry.page end
        if entry.title:find("^%s*ГЛАВА ") then chapters = chapters + 1 end
    end
    assert(first_page and notes_page and chapters == 13, "Incomplete contents")
    local first, first_link_page
    local targets = {}
    for page = first_page, notes_page - 1 do
        view:gotoPage(page)
        for _, link in ipairs(view:getPageLinks(true) or {}) do
            assert(view:isXPointerInDocument(link.section), "Broken link")
            -- Use ReaderLink's default footnote tests, trusting the source anchor.
            assert(view:isLinkToFootnote(link.a_xpointer, link.section, 0xDF7E, 10000))
            targets[link.section] = true
            if not first then first, first_link_page = link, page end
        end
    end
    local count = 0
    for _ in pairs(targets) do count = count + 1 end
    assert(count == tonumber(os.getenv("EXPECTED_NOTES")), "Missing footnote targets")
    view:gotoPage(first_link_page)
    assert(reader.link:showAsFootnotePopup({
        xpointer = first.section, from_xpointer = first.a_xpointer,
    }, true), "Could not open first footnote")
    UIManager:scheduleIn(0.2, function()
        print("KOReader OK", doc:getDocumentFormat(), doc:getPageCount(), "pages", count, "notes")
        os.exit(0)
    end)
end)
