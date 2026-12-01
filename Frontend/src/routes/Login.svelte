<!--

* create a simple form that takes an email
* post {email:<input>} to <base_url>/api/session/otp, this will send an email to the given address.
* The address contains a link to <base_url>/login?otp=<token>
* So when a token is posted to that page, this token should sent via GET request to <base_url>/api/session/validate/<token>, this returns something like {"session_id":"4f8d9dba-3e76-442e-8f80-98c9a60c0c97","expiration":"2026-11-30T19:01:47.091941","user":{"email":"stephan.richter@uni-jena.de","name":"stephan.richter@uni-jena.de","projects":[],"is_admin":true}}
* from that data, extract the session_id and set it as cookie
* the get and post methods in lib/api.svelte.js take care, that these credentials are sent to the backend with each request

-->

<script>
    import { onMount } from 'svelte';
    import { useTinyRouter } from 'svelte-tiny-router';
    import { get, post } from '../lib/api.svelte.js';
    const router = useTinyRouter();
    let email = $state("");
    let message = $state("");
    let submitting = $state(false);
    async function requestLink(event){
        event.preventDefault();
        if (submitting) return;
        submitting = true;
        message = "";
        try {
            const response = await post("session/otp", { email });
            message = response.ok
                ? "Check your email for a sign-in link."
                : "Unable to request a sign-in link. Please try again.";
        } catch {
            message = "Unable to contact the server. Please try again.";
        } finally {
            submitting = false;
        }
    }
    async function validateToken(otp){
        if (submitting) return;
        submitting = true;
        message = "";
        try {
            const response = await get(`session/validate/${encodeURIComponent(otp)}`);
            if (!response.ok) {
                message = response.status === 401
                    ? "This link is invalid or expired. Please request a new link."
                    : "Unable to validate the sign-in link. Please try again.";
                return;
            }
            const session = await response.json();
            if (typeof session?.session_id !== "string" || !session.session_id) {
                message = "Invalid session response. Please request a new link.";
                return;
            }
            document.cookie = `session_id=${encodeURIComponent(session.session_id)}; Path=/; SameSite=Lax`;
            message = "Sign-in link accepted.";
        } catch {
            message = "Unable to confirm sign-in. Please request a new link.";
        } finally {
            submitting = false;
        }
    }
    onMount(() => {
        const otp = router.getQueryParam("otp");
        if (otp) {
            router.removeQueryParams(["otp"]);
            validateToken(otp);
        }
    });
</script>

<h2 style="margin-bottom: 0.25rem;">Sign in</h2>
<form onsubmit={requestLink}>
    <label>
        Email address
        <input bind:value={email} type="email" disabled={submitting} required/>
    </label>
    <button disabled={submitting}>Send sign-in link</button>
</form>
<p role="status">{submitting ? "Please wait…" : message}</p>