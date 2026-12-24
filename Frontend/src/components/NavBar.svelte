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
            } else if (anchor.href !== window.location.href) router.navigate(href);
        }
        return false;
    }

</script>

<style>
    header{
        background: black;
        text-align: center;
        margin: 0;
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
        <a href="/batches"  {onclick}>Experiments</a>
        <a href="/projects" {onclick}>Projects</a>
        <a href="/people"   {onclick}>People</a>
        <a href="/profile"  {onclick}>Profile</a>
    </nav>
    <button onclick={logout}>Logout {user.name}</button>
</header>