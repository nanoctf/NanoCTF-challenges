
function rotateLeft(value, shift) {
    return ((value << shift) | (value >>> (32 - shift))) >>> 0;
}

function verify(input) {
    if (input.length !== 24) return false;

    let a = 0x243F6A88;
    let b = 0x85A308D3;
    let c = 0x13198A2E;

    for (let i = 0; i < input.length; i++) {
        const x = input.charCodeAt(i);

        a = Math.imul(
            a ^ (x + Math.imul(i, 0x045D9F3B)),
            0x01000193
        ) >>> 0;

        b = (
            rotateLeft(b ^ a, (i % 13) + 5) +
            Math.imul(
                x ^ Math.imul(i, 0x9E37),
                0x27D4EB2D
            )
        ) >>> 0;

        c = Math.imul(
            (c + (a ^ rotateLeft(b, 7) ^ Math.imul(x, 0x165667B1))) >>> 0,
            0x9E3779B1
        ) >>> 0;
    }

    return (
        a === 0x4703484A &&
        b === 0xC850B294 &&
        c === 0x28CA5D81
    );
}

console.log("I like JavaScript. Do you like JavaScript?");

const input = prompt("Enter the secret input:");

if (input !== null && verify(input)) {
    console.log("Correct! Here's your reward:");
    console.log("nanoCTF{v1rtu4l_m4ch1n3s_4r3_fun}");
} else {
    console.log("Wrong input. Try harder.");
}