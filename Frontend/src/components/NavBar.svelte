<script>
    import { useTinyRouter } from 'svelte-tiny-router';
    import { logout, user } from '../lib/user.svelte';

    let router = useTinyRouter();

    function onclick(e){
        e.preventDefault();
        let anchor = e.currentTarget;
        let href   = anchor.getAttribute('href');
        if (href) {
            if (href.includes('://')) {
                window.location.href = href;
            } else router.navigate(href);
        }
        return false;
    }

</script>

<style>
    header{
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        background: black;
        text-align: center;
    }
    a {
        padding: 10px;
    }
    nav{
        display: inline;
    }
</style>

<header>
    <nav>
        <a href="/batches"  {onclick}>Batches</a>
        <a href="/projects" {onclick}>Projects</a>
        <a href="/people"   {onclick}>People</a>
        <a href="/profile"  {onclick}>Profile</a>
    </nav>
    <button onclick={logout}>Logout {user.name}</button>
</header>