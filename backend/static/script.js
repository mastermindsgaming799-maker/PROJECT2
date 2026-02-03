document.addEventListener("DOMContentLoaded", () => {

    const outputBox = document.getElementById("outputBox");
    const loader = document.getElementById("loader");

    function showLoader() {
        loader.classList.remove("hidden");
        outputBox.textContent = "$ scanning in progress...\n";
    }

    function hideLoader() {
        loader.classList.add("hidden");
    }

    function typeEffect(text) {
        outputBox.textContent = "";
        let i = 0;
        let interval = setInterval(() => {
            outputBox.textContent += text.charAt(i);
            i++;
            if (i >= text.length) clearInterval(interval);
        }, 5);
    }

    window.startNmap = function () {
        let ip = document.getElementById("targetIP").value;
        if (!ip) {
            alert("Enter target IP");
            return;
        }

        showLoader();

        fetch('/nmap_scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ target: ip })
        })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            typeEffect(data.output);
        });
    };

    window.wifiScan = function () {
        showLoader();
        fetch('/wifi_scan', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            typeEffect(data.output);
        });
    };

    window.deauthAttack = function () {
        showLoader();
        fetch('/deauth', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            typeEffect(data.output);
        });
    };
    function runExploit() {
    showLoader();

    fetch('/exploit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            service: "ftp",
            version: "vsftpd 2.3.4"
        })
    })
    .then(res => res.json())
    .then(data => {
        hideLoader();
        typeEffect(data.output);
    });
}


    window.generateReport = function () {
        showLoader();
        fetch('/report', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            hideLoader();
            typeEffect(data.output);
        });
    };

});
