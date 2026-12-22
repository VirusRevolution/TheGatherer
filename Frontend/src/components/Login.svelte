<script>
    import { onMount }       from 'svelte';
    import { useTinyRouter } from 'svelte-tiny-router';
    import { get, post }     from '../lib/api.svelte.js';
    import { user }          from '../lib/user.svelte.js';

    const router   = useTinyRouter();
    let email      = $state("");
    let status     = $state("processing");
    let disabled   = $state(false);

    async function onsubmit(event){
        event.preventDefault();
        if (disabled) return;
        disabled = true;
        try {
            const resp = await post("session/otp", { email });
            status     = resp.ok ? "email_sent" : "email_failed";
        } catch {
            status = "no_server";
        } finally {
            disabled = false;
        }
    }

    async function validateToken(otp){
        if (disabled || !otp) return
        disabled = true;

        status = "";
        try {
            const response = await get(`session/validate/${encodeURIComponent(otp)}`);
            if (!response.ok) return "validation_failed";
            const json = await response.json();
            if (typeof json?.session_id !== "string" || !json.session_id) return "session_failed";
            if (typeof json?.user === 'object') Object.assign(user, json.user); // merge received user properties into user object
            // SET COOKIE
            document.cookie = `session_id=${encodeURIComponent(json.session_id)}; Path=/; SameSite=Lax`;
            return "logged_id";
        } catch {
            return "validation_failed";
        } finally {
            disabled = false;
        }
    }

    function getCookieByName(name) {
        const cookies = document.cookie.split(";");
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + "="))  return cookie.substring(name.length + 1);
        }
        return null;
    }

    async function load_user(){
        const resp = await get('session/user');
        if (resp.ok){
            const json = await resp.json();
            Object.assign(user, json); // merge received user properties into user object
            return true;
        }
        status = "user_failed";
        return false;
    }

    async function check_user(){
        const otp = router.getQueryParam("otp");
        if (otp) router.removeQueryParams(["otp"]);
        if (user.name) return;
        const session_id = getCookieByName('session_id');
        if (session_id && await load_user()) {
            status = 'logged_in';
            return;
        }
        status = otp ? await validateToken(otp) : "logged_out";
    }

    onMount(check_user);
</script>

<style>
    section{
        display: inline-block;
        text-align: center;
        border: 1px solid gray;
        border-radius: 20px;
        position: fixed;
        width: min(400px, calc(100vw - 2rem));
        min-height: 220px;
        max-height: calc(100vh - 2rem);
        overflow: auto;
        padding: 1rem;
        box-sizing: border-box;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
    }
    button{
        margin: 10px;
    }
</style>

<section>
    <h2>Sign in</h2>
    <form {onsubmit} >
        <input bind:value={email} type="email" {disabled} required placeholder="Email address"/><br/>
        <button {disabled}>Send sign-in link</button>
    </form>

    {#if status == 'processing'}
    <span>Checking session validity…</span>
    {:else if status == 'email_sent' }
    <span>One time password sent. Please check your mail at {email}</span>
    {:else if status == 'email_failed' }
    <span>Failed to send email to {email}!</span>
    {:else if status == 'user_failed' }
    <span>Failed to load user.</span>
    {:else if status == 'logged_out'}
    <span>You are not logged in.</span>
    {:else if status == 'no_server'}
    <span>Unable to reach backend.</span>
    {:else if status == 'validation_failed'}
    <span>Unknown or invalid one-time password!</span>
    {:else}
    <span>{status}</span>
    {/if}
</section>