import os
import sys
import fs_tools

def run_tests():
    print("==================================================")
    print("Running unit and integration tests for fs_tools.py")
    print("==================================================")
    
    # 1. Test Sandboxing Paths
    print("\n[Test 1] Sandbox Path Restriction validation...")
    try:
        # Relative path that goes outside project root
        fs_tools.check_sandbox("../../../passwd")
        print("❌ FAILED: Should have blocked relative path traversal out of project root.")
        sys.exit(1)
    except PermissionError as e:
        print(f"✅ PASSED: Path traversal blocked correctly. Message: {e}")
        
    try:
        # Absolute path outside root
        fs_tools.check_sandbox("/etc/passwd")
        print("❌ FAILED: Should have blocked absolute path traversal outside project root.")
        sys.exit(1)
    except PermissionError as e:
        print(f"✅ PASSED: Absolute path traversal blocked correctly. Message: {e}")

    try:
        # Safe path inside project root
        safe_path = fs_tools.check_sandbox("resumes/resume_john_doe.txt")
        print(f"✅ PASSED: Allowed safe path. Resolved: {safe_path}")
    except PermissionError as e:
        print(f"❌ FAILED: Should have allowed safe path. Error: {e}")
        sys.exit(1)

    # 2. Test list_files
    print("\n[Test 2] list_files validation...")
    files = fs_tools.list_files("resumes")
    if isinstance(files, list) and not (files and "status" in files[0] and files[0]["status"] == "error"):
        print(f"✅ PASSED: Found {len(files)} files in 'resumes' folder.")
    else:
        print(f"❌ FAILED: list_files failed. Result: {files}")
        sys.exit(1)

    # Test extension filter
    pdf_files = fs_tools.list_files("resumes", extension=".pdf")
    pdf_names = [f['name'] for f in pdf_files]
    if len(pdf_files) > 0 and all(name.endswith('.pdf') for name in pdf_names) and 'resume_bob_johnson.pdf' in pdf_names:
        print(f"✅ PASSED: Filtered files correctly by extension (.pdf). Found: {pdf_names}")
    else:
        print(f"❌ FAILED: Extension filter failed. Result: {pdf_files}")
        sys.exit(1)

    # 3. Test read_file for .txt
    print("\n[Test 3] read_file (.txt) validation...")
    txt_res = fs_tools.read_file("resumes/resume_john_doe.txt")
    if txt_res["status"] == "success":
        print(f"✅ PASSED: Read TXT successfully.")
        print(f"   Format: {txt_res['metadata']['format']}, Size: {txt_res['metadata']['size_bytes']} bytes, Word Count: {txt_res['metadata']['word_count']}")
        if "FastAPI" in txt_res["content"]:
            print("   Parsed text includes expected keyword 'FastAPI'.")
        else:
            print("❌ FAILED: Parsed text does not contain 'FastAPI'.")
            sys.exit(1)
    else:
        print(f"❌ FAILED: read_file failed on TXT. Result: {txt_res}")
        sys.exit(1)

    # 4. Test read_file for .docx
    print("\n[Test 4] read_file (.docx) validation...")
    docx_res = fs_tools.read_file("resumes/resume_jane_smith.docx")
    if docx_res["status"] == "success":
        print(f"✅ PASSED: Read DOCX successfully.")
        print(f"   Format: {docx_res['metadata']['format']}, Size: {docx_res['metadata']['size_bytes']} bytes, Word Count: {docx_res['metadata']['word_count']}")
        if "TailwindCSS" in docx_res["content"]:
            print("   Parsed text includes expected keyword 'TailwindCSS'.")
        else:
            print("❌ FAILED: Parsed text does not contain 'TailwindCSS'.")
            sys.exit(1)
    else:
        print(f"❌ FAILED: read_file failed on DOCX. Result: {docx_res}")
        sys.exit(1)

    # 5. Test read_file for .pdf
    print("\n[Test 5] read_file (.pdf) validation...")
    pdf_res = fs_tools.read_file("resumes/resume_bob_johnson.pdf")
    if pdf_res["status"] == "success":
        print(f"✅ PASSED: Read PDF successfully.")
        print(f"   Format: {pdf_res['metadata']['format']}, Size: {pdf_res['metadata']['size_bytes']} bytes, Word Count: {pdf_res['metadata']['word_count']}")
        if "Spark" in pdf_res["content"]:
            print("   Parsed text includes expected keyword 'Spark'.")
        else:
            print("❌ FAILED: Parsed text does not contain 'Spark'.")
            sys.exit(1)
    else:
        print(f"❌ FAILED: read_file failed on PDF. Result: {pdf_res}")
        sys.exit(1)

    # 6. Test read_file for .pptx
    print("\n[Test 6] read_file (.pptx) validation...")
    pptx_res = fs_tools.read_file("resumes/resume_david_wilson.pptx")
    if pptx_res["status"] == "success":
        print(f"✅ PASSED: Read PPTX successfully.")
        print(f"   Format: {pptx_res['metadata']['format']}, Size: {pptx_res['metadata']['size_bytes']} bytes, Word Count: {pptx_res['metadata']['word_count']}")
        if "Kubernetes" in pptx_res["content"]:
            print("   Parsed text includes expected keyword 'Kubernetes'.")
        else:
            print("❌ FAILED: Parsed text does not contain 'Kubernetes'.")
            sys.exit(1)
    else:
        print(f"❌ FAILED: read_file failed on PPTX. Result: {pptx_res}")
        sys.exit(1)

    # 7. Test search_in_file
    print("\n[Test 7] search_in_file validation...")
    search_res = fs_tools.search_in_file("resumes/resume_john_doe.txt", "FastAPI")
    if search_res["status"] == "success" and search_res["occurrences"] > 0:
        print(f"✅ PASSED: Search found {search_res['occurrences']} occurrences of 'FastAPI'.")
        for match in search_res["matches"]:
            print(f"   Line {match['line_number']}: {match['line_content']}")
    else:
        print(f"❌ FAILED: search_in_file failed. Result: {search_res}")
        sys.exit(1)

    # 8. Test write_file
    print("\n[Test 8] write_file validation...")
    write_res = fs_tools.write_file("outputs/test_output.txt", "This is an automated test write payload.")
    if write_res["status"] == "success":
        print(f"✅ PASSED: Successfully wrote test file to: {write_res['filepath']}")
        # Verify it can be read
        check_read = fs_tools.read_file("outputs/test_output.txt")
        if check_read["status"] == "success" and "automated test write" in check_read["content"]:
            print("   Verified content matches what was written.")
        else:
            print("❌ FAILED: Read back contents did not match written content.")
            sys.exit(1)
    else:
        print(f"❌ FAILED: write_file failed. Result: {write_res}")
        sys.exit(1)

    # Clean up test output
    if os.path.exists("outputs/test_output.txt"):
        os.remove("outputs/test_output.txt")
        print("   Cleaned up test file.")

    print("\n==================================================")
    print("🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
